// Prevents additional console window on Windows in release
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::io::{BufRead, BufReader};
use std::process::{Child, Command, Stdio};
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tauri::{AppHandle, Manager, RunEvent, WindowEvent};
use tauri_plugin_shell::process::{CommandChild, CommandEvent};
use tauri_plugin_shell::ShellExt;

enum SidecarChild {
    Shell(CommandChild),
    Std(Child),
}

impl SidecarChild {
    fn kill(self) {
        match self {
            SidecarChild::Shell(child) => {
                let _ = child.kill();
            }
            SidecarChild::Std(mut child) => {
                let _ = child.kill();
            }
        }
    }
}

#[allow(dead_code)]
struct SidecarState {
    child: Arc<Mutex<Option<SidecarChild>>>,
    server_url: Arc<Mutex<Option<String>>>,
}

fn main() {
    let sidecar_child: Arc<Mutex<Option<SidecarChild>>> = Arc::new(Mutex::new(None));
    let server_url: Arc<Mutex<Option<String>>> = Arc::new(Mutex::new(None));

    let child_clone = Arc::clone(&sidecar_child);
    let url_clone = Arc::clone(&server_url);

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_process::init())
        .manage(SidecarState {
            child: Arc::clone(&sidecar_child),
            server_url: Arc::clone(&server_url),
        })
        .setup(move |app| {
            let handle = app.handle().clone();
            let child_ref = Arc::clone(&child_clone);
            let url_ref = Arc::clone(&url_clone);

            // Spawn sidecar in a background thread
            std::thread::spawn(move || {
                spawn_and_monitor_sidecar(&handle, child_ref, url_ref);
            });

            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building tauri application")
        .run(move |_app_handle, event| match event {
            RunEvent::WindowEvent {
                event: WindowEvent::CloseRequested { .. },
                ..
            }
            | RunEvent::Exit => {
                // Terminate sidecar cleanly upon application exit
                if let Ok(mut lock) = sidecar_child.lock() {
                    if let Some(child) = lock.take() {
                        println!("[Tauri] Terminating LegacyRyta sidecar process...");
                        child.kill();
                    }
                }
            }
            _ => {}
        });
}

fn handle_ready_url(app: &AppHandle, url_lock: &Arc<Mutex<Option<String>>>, url: String) {
    println!("[Tauri] Server ready at: {}", url);
    if let Ok(mut u_lock) = url_lock.lock() {
        *u_lock = Some(url.clone());
    }

    // Poll backend health until responsive
    wait_for_health(&url);

    // Navigate main window to the backend server URL
    if let Some(window) = app.get_webview_window("main") {
        if let Ok(parsed_url) = url.parse() {
            println!("[Tauri] Navigating webview window to: {}", parsed_url);
            let _ = window.navigate(parsed_url);
        }
    }
}

fn spawn_and_monitor_sidecar(
    app: &AppHandle,
    child_lock: Arc<Mutex<Option<SidecarChild>>>,
    url_lock: Arc<Mutex<Option<String>>>,
) {
    let current_pid = std::process::id();
    println!("[Tauri] Spawning LegacyRyta core sidecar (Parent PID: {})...", current_pid);

    // 1. Try spawning via Tauri sidecar plugin first
    let command_res = app.shell().sidecar("legacyryta-core");

    if let Ok(cmd) = command_res {
        match cmd.args(["--parent-pid", &current_pid.to_string()]).spawn() {
            Ok((mut rx, child)) => {
                println!("[Tauri] Successfully spawned sidecar via Tauri shell plugin");
                if let Ok(mut lock) = child_lock.lock() {
                    *lock = Some(SidecarChild::Shell(child));
                }

                let handle_clone = app.clone();
                let url_lock_clone = Arc::clone(&url_lock);
                tauri::async_runtime::spawn(async move {
                    let mut detected = false;
                    while let Some(event) = rx.recv().await {
                        match event {
                            CommandEvent::Stdout(line_bytes) => {
                                let text = String::from_utf8_lossy(&line_bytes);
                                for line in text.lines() {
                                    println!("[Sidecar] {}", line);
                                    if !detected && line.starts_with("LEGACYRYTA_READY:") {
                                        detected = true;
                                        let url = line.trim_start_matches("LEGACYRYTA_READY:").trim().to_string();
                                        let h = handle_clone.clone();
                                        let u = Arc::clone(&url_lock_clone);
                                        std::thread::spawn(move || {
                                            handle_ready_url(&h, &u, url);
                                        });
                                    }
                                }
                            }
                            CommandEvent::Stderr(line_bytes) => {
                                let text = String::from_utf8_lossy(&line_bytes);
                                for line in text.lines() {
                                    eprintln!("[Sidecar Err] {}", line);
                                }
                            }
                            CommandEvent::Terminated(payload) => {
                                println!("[Sidecar] Process terminated with status: {:?}", payload.code);
                                break;
                            }
                            CommandEvent::Error(err) => {
                                eprintln!("[Sidecar Error] {}", err);
                                break;
                            }
                            _ => {}
                        }
                    }
                });
                return;
            }
            Err(err) => {
                println!("[Tauri] Shell sidecar spawn failed ({}), attempting standard binary fallback...", err);
            }
        }
    } else {
        println!("[Tauri] Sidecar resolve failed, attempting direct path spawn...");
    }

    // 2. Fallback: spawn standard binary from candidate paths
    let host_triple = match (std::env::consts::OS, std::env::consts::ARCH) {
        ("linux", "x86_64") => "x86_64-unknown-linux-gnu",
        ("windows", "x86_64") => "x86_64-pc-windows-msvc",
        ("macos", "x86_64") => "x86_64-apple-darwin",
        ("macos", "aarch64") => "aarch64-apple-darwin",
        _ => "",
    };
    let ext = if cfg!(windows) { ".exe" } else { "" };

    let mut candidate_paths = vec![
        std::path::PathBuf::from(format!("src-tauri/bin/legacyryta-core-{}{}", host_triple, ext)),
        std::path::PathBuf::from(format!("src-tauri/bin/legacyryta-core{}", ext)),
        std::path::PathBuf::from(format!("bin/legacyryta-core-{}{}", host_triple, ext)),
        std::path::PathBuf::from(format!("bin/legacyryta-core{}", ext)),
    ];

    if let Ok(current_exe) = std::env::current_exe() {
        if let Some(parent) = current_exe.parent() {
            candidate_paths.push(parent.join("bin").join(format!("legacyryta-core-{}{}", host_triple, ext)));
            candidate_paths.push(parent.join("bin").join(format!("legacyryta-core{}", ext)));
            candidate_paths.push(parent.join(format!("legacyryta-core-{}{}", host_triple, ext)));
            candidate_paths.push(parent.join(format!("legacyryta-core{}", ext)));
        }
    }

    let mut spawned_child = None;
    for path in &candidate_paths {
        if path.exists() {
            println!("[Tauri] Found sidecar binary candidate at: {:?}", path);
            let res = Command::new(path)
                .arg("--parent-pid")
                .arg(current_pid.to_string())
                .stdout(Stdio::piped())
                .stderr(Stdio::piped())
                .spawn();

            if let Ok(child) = res {
                spawned_child = Some(child);
                break;
            }
        }
    }

    // 3. Development fallback: python entrypoint
    if spawned_child.is_none() {
        println!("[Tauri] Binary not found; attempting python runtime fallback...");
        let python_candidates = [
            std::path::PathBuf::from("../../../.venv/bin/python"),
            std::path::PathBuf::from("../../../.venv/Scripts/python.exe"),
            std::path::PathBuf::from(".venv/bin/python"),
            std::path::PathBuf::from(".venv/Scripts/python.exe"),
            std::path::PathBuf::from("python3"),
            std::path::PathBuf::from("python"),
        ];

        for py in &python_candidates {
            let res = Command::new(py)
                .args(["-m", "legacyryta.desktop_server", "--parent-pid", &current_pid.to_string()])
                .stdout(Stdio::piped())
                .stderr(Stdio::piped())
                .spawn();

            if let Ok(child) = res {
                println!("[Tauri] Spawned sidecar using Python interpreter: {:?}", py);
                spawned_child = Some(child);
                break;
            }
        }
    }

    if let Some(mut child) = spawned_child {
        let handle_clone = app.clone();
        let url_lock_clone = Arc::clone(&url_lock);

        if let Some(stdout) = child.stdout.take() {
            std::thread::spawn(move || {
                let reader = BufReader::new(stdout);
                let mut detected = false;
                for line in reader.lines().flatten() {
                    println!("[Sidecar] {}", line);
                    if !detected && line.starts_with("LEGACYRYTA_READY:") {
                        detected = true;
                        let url = line.trim_start_matches("LEGACYRYTA_READY:").trim().to_string();
                        let h = handle_clone.clone();
                        let u = Arc::clone(&url_lock_clone);
                        std::thread::spawn(move || {
                            handle_ready_url(&h, &u, url);
                        });
                    }
                }
            });
        }

        if let Some(stderr) = child.stderr.take() {
            std::thread::spawn(move || {
                let reader = BufReader::new(stderr);
                for line in reader.lines().flatten() {
                    eprintln!("[Sidecar Err] {}", line);
                }
            });
        }

        if let Ok(mut lock) = child_lock.lock() {
            *lock = Some(SidecarChild::Std(child));
        }
    } else {
        eprintln!("[Tauri] Error: Could not launch LegacyRyta Python sidecar backend!");
    }
}

fn wait_for_health(url: &str) {
    let test_endpoint = format!("{}/api/project/autosave", url);
    for _ in 0..30 {
        if let Ok(res) = reqwest::blocking::get(&test_endpoint) {
            if res.status().is_success() {
                println!("[Tauri] Backend health verified!");
                return;
            }
        }
        std::thread::sleep(Duration::from_millis(200));
    }
}

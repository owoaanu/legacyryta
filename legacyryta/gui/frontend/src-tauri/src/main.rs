// Prevents additional console window on Windows in release
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::io::{BufRead, BufReader};
use std::process::{Child, Command, Stdio};
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tauri::{AppHandle, Manager, RunEvent, WindowEvent};
use tauri_plugin_shell::ShellExt;

struct SidecarState {
    child: Arc<Mutex<Option<Child>>>,
    server_url: Arc<Mutex<Option<String>>>,
}

fn main() {
    let sidecar_child: Arc<Mutex<Option<Child>>> = Arc::new(Mutex::new(None));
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
                    if let Some(mut child) = lock.take() {
                        println!("[Tauri] Terminating LegacyRyta sidecar process...");
                        let _ = child.kill();
                    }
                }
            }
            _ => {}
        });
}

fn spawn_and_monitor_sidecar(
    app: &AppHandle,
    child_lock: Arc<Mutex<Option<Child>>>,
    url_lock: Arc<Mutex<Option<String>>>,
) {
    let current_pid = std::process::id();
    println!("[Tauri] Spawning LegacyRyta core sidecar (Parent PID: {})...", current_pid);

    // Try spawning via Tauri sidecar plugin first
    let command_res = app.shell().sidecar("legacyryta-core");

    let mut spawned_child = match command_res {
        Ok(cmd) => {
            // Add parent-pid argument
            match cmd.args(["--parent-pid", &current_pid.to_string()]).spawn() {
                Ok((_rx, child)) => {
                    println!("[Tauri] Spawned sidecar via Tauri shell plugin");
                    // Tauri CommandChild - fallback to standard std::process if needed
                    None
                }
                Err(err) => {
                    println!("[Tauri] Shell sidecar spawn failed ({}), attempting standard binary fallback...", err);
                    None
                }
            }
        }
        Err(err) => {
            println!("[Tauri] Sidecar resolve failed ({}), attempting direct path spawn...", err);
            None
        }
    };

    // Fallback: spawn standard process from candidate paths
    if spawned_child.is_none() {
        let candidate_paths = [
            // Next to executable in bin/
            std::env::current_exe()
                .ok()
                .and_then(|p| p.parent().map(|dir| dir.join("bin").join("legacyryta-core")))
                .unwrap_or_default(),
            // Local target triple in src-tauri/bin
            std::path::PathBuf::from("src-tauri/bin/legacyryta-core"),
            // Fallback: run python entrypoint directly in dev mode
            std::path::PathBuf::from("../../desktop_server.py"),
        ];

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

        // Development fallback: python -m legacyryta.desktop_server
        if spawned_child.is_none() {
            println!("[Tauri] Binary not found; attempting python runtime fallback (.venv/bin/python)...");
            let venv_python = std::path::PathBuf::from("../../../.venv/bin/python");
            let python_exe = if venv_python.exists() {
                venv_python
            } else {
                std::path::PathBuf::from("python")
            };

            let res = Command::new(python_exe)
                .args(["-m", "legacyryta.desktop_server", "--parent-pid", &current_pid.to_string()])
                .stdout(Stdio::piped())
                .stderr(Stdio::piped())
                .spawn();

            if let Ok(child) = res {
                spawned_child = Some(child);
            }
        }
    }

    if let Some(mut child) = spawned_child {
        if let Some(stdout) = child.stdout.take() {
            let reader = BufReader::new(stdout);
            let mut detected_url = None;

            for line in reader.lines().flatten() {
                println!("[Sidecar] {}", line);
                if line.starts_with("LEGACYRYTA_READY:") {
                    let url = line.trim_start_matches("LEGACYRYTA_READY:").trim().to_string();
                    detected_url = Some(url);
                    break;
                }
            }

            if let Some(url) = detected_url {
                println!("[Tauri] Server ready at: {}", url);
                if let Ok(mut u_lock) = url_lock.lock() {
                    *u_lock = Some(url.clone());
                }

                // Poll readiness
                wait_for_health(&url);

                // Navigate main window to the server URL
                if let Some(window) = app.get_webview_window("main") {
                    if let Ok(parsed_url) = url.parse() {
                        let _ = window.navigate(parsed_url);
                    }
                }
            }
        }

        if let Ok(mut lock) = child_lock.lock() {
            *lock = Some(child);
        }
    } else {
        eprintln!("[Tauri] Error: Could not launch Python sidecar backend!");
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

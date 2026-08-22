import os
import zipfile
import xml.etree.ElementTree as ET
import subprocess
import shutil

def validate_epubcheck(epub_path: str) -> tuple[bool, list[str]]:
    """Runs external epubcheck CLI tool if available on system PATH."""
    epubcheck_bin = shutil.which("epubcheck")
    if not epubcheck_bin:
        return True, []
    try:
        res = subprocess.run([epubcheck_bin, epub_path], capture_output=True, text=True)
        if res.returncode != 0:
            return False, [res.stderr.strip() or res.stdout.strip()]
    except Exception as e:
        return False, [f"epubcheck execution failed: {e}"]
    return True, []

def validate_epub(epub_path: str) -> tuple[bool, list[str]]:
    """Validates an EPUB3 file for structural completeness and spec conformance.

    Returns:
        (is_valid, list_of_errors)
    """
    errors = []
    
    if not os.path.exists(epub_path):
        errors.append(f"File not found: {epub_path}")
        return False, errors

    if not zipfile.is_zipfile(epub_path):
        errors.append("File is not a valid zip archive.")
        return False, errors

    try:
        with zipfile.ZipFile(epub_path, "r") as z:
            namelist = z.namelist()

            # 1. Check mimetype file
            if not namelist:
                errors.append("EPUB archive is empty.")
                return False, errors

            # mimetype MUST be the very first file
            if namelist[0] != "mimetype":
                errors.append(f"The first file in the archive must be 'mimetype', found '{namelist[0]}'")
            
            # mimetype MUST be stored (uncompressed)
            info = z.getinfo("mimetype")
            if info.compress_type != zipfile.ZIP_STORED:
                errors.append("The 'mimetype' file must be stored uncompressed (ZIP_STORED).")

            # mimetype content MUST be exactly 'application/epub+zip'
            content = z.read("mimetype").decode("utf-8").strip()
            if content != "application/epub+zip":
                errors.append(f"The content of 'mimetype' must be 'application/epub+zip', found '{content}'")

            # 2. Check META-INF/container.xml
            if "META-INF/container.xml" not in namelist:
                errors.append("Missing META-INF/container.xml")
                return False, errors

            # Read container.xml to locate content.opf
            try:
                container_data = z.read("META-INF/container.xml")
                root = ET.fromstring(container_data)
                # Find full-path attribute in rootfile
                rootfile = root.find(".//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile")
                if rootfile is None:
                    errors.append("No rootfile element found in container.xml")
                    return False, errors
                
                opf_path = rootfile.get("full-path")
                if not opf_path:
                    errors.append("No full-path attribute in rootfile element")
                    return False, errors
            except Exception as e:
                errors.append(f"Failed to parse META-INF/container.xml: {e}")
                return False, errors

            # 3. Check OPF file
            if opf_path not in namelist:
                errors.append(f"Referenced package document '{opf_path}' not found in archive.")
                return False, errors

            try:
                opf_data = z.read(opf_path)
                opf_root = ET.fromstring(opf_data)
                
                # OPF Namespace maps
                ns = {
                    'opf': 'http://www.idpf.org/2007/opf',
                    'dc': 'http://purl.org/dc/elements/1.1/'
                }

                # Extract manifest items
                manifest_items = opf_root.find(".//opf:manifest", ns)
                if manifest_items is None:
                    # Let's try without namespaces as fallback
                    manifest_items = opf_root.find(".//manifest")
                    if manifest_items is None:
                        errors.append("No manifest element found in package document")
                        return False, errors

                manifest_hrefs = {}
                opf_dir = os.path.dirname(opf_path)
                
                for item in manifest_items:
                    item_id = item.get("id")
                    item_href = item.get("href")
                    if not item_id or not item_href:
                        errors.append("Manifest item missing id or href attributes.")
                        continue
                        
                    # Calculate path inside zip relative to OPF directory
                    if opf_dir:
                        full_href = f"{opf_dir}/{item_href}"
                    else:
                        full_href = item_href
                        
                    manifest_hrefs[item_id] = full_href
                    
                    if full_href not in namelist:
                        errors.append(f"Manifest item '{item_id}' references '{full_href}' which is missing from the archive.")

                # Extract spine items
                spine_el = opf_root.find(".//opf:spine", ns)
                if spine_el is None:
                    spine_el = opf_root.find(".//spine")
                    if spine_el is None:
                        errors.append("No spine element found in package document")
                        return False, errors

                for itemref in spine_el:
                    idref = itemref.get("idref")
                    if not idref:
                        errors.append("Spine itemref missing idref attribute.")
                        continue
                    if idref not in manifest_hrefs:
                        errors.append(f"Spine itemref references ID '{idref}' which is not defined in manifest.")

                # 4. Check XML well-formedness of XHTML documents
                for item_id, file_path in manifest_hrefs.items():
                    if file_path.endswith((".xhtml", ".html", ".xml")):
                        try:
                            file_data = z.read(file_path)
                            # Parse it to verify XML well-formedness
                            ET.fromstring(file_data)
                        except Exception as e:
                            errors.append(f"XHTML document '{file_path}' is not well-formed XML: {e}")

            except Exception as e:
                errors.append(f"Failed to parse package document '{opf_path}': {e}")
                return False, errors

    except Exception as e:
        errors.append(f"Failed to read zip archive: {e}")
        return False, errors

    # 5. Run epubcheck CLI if available
    ec_valid, ec_errors = validate_epubcheck(epub_path)
    if not ec_valid:
        errors.extend(ec_errors)

    return len(errors) == 0, errors


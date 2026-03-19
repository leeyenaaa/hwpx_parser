import subprocess
import pyautogui
import time
import os

def odt_to_hwpx(odt_path, pdf_output_dir, hwpx_output_dir):
    """
    Converts an ODT file to HWPX by first converting it to PDF using LibreOffice,
    then using Hancom Office to save the PDF as HWPX via GUI automation.

    Args:
        odt_path (str): Path to the input ODT file.
        pdf_output_dir (str): Directory where the intermediate PDF will be saved.
        hwpx_output_dir (str): Directory where the HWPX file will be saved.
    """
    try:
        # Step 1: Convert ODT to PDF using LibreOffice
        print("Converting ODT to PDF using LibreOffice...")
        libreoffice_path = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
        if not os.path.exists(libreoffice_path):
            raise FileNotFoundError("LibreOffice is not installed or the path is incorrect.")

        # Ensure output directories exist
        os.makedirs(pdf_output_dir, exist_ok=True)
        os.makedirs(hwpx_output_dir, exist_ok=True)

        subprocess.run(
            [libreoffice_path, "--headless", "--convert-to", "pdf", odt_path, "--outdir", pdf_output_dir],
            check=True
        )
        print(f"PDF successfully created in: {pdf_output_dir}")

        # Step 2: Open PDF in Hancom Office (HWPX)
        print("Opening PDF in Hancom Office to convert to HWPX...")
        pdf_path = os.path.join(pdf_output_dir, os.path.basename(odt_path).replace(".odt", ".pdf"))
        if not os.path.exists(pdf_path):
            raise FileNotFoundError("PDF file not created properly.")

        hancom_path = "/Applications/Hancom Office HWP.app"
        subprocess.run(["open", "-a", hancom_path, pdf_path])
        time.sleep(5)  # Wait for Hancom Office to open the file

        # Step 3: Automate GUI actions to save as HWPX
        print("Automating GUI to save as HWPX...")
        pyautogui.hotkey("command", "s")  # Save shortcut
        time.sleep(1)

        # Save the HWPX file to the specified directory
        hwpx_output_path = os.path.join(hwpx_output_dir, "output.hwpx")
        pyautogui.write(hwpx_output_path)  # Enter output file path
        pyautogui.press("enter")
        time.sleep(5)  # Wait for the file to be saved

        print(f"HWPX file successfully saved in: {hwpx_output_path}")

    except Exception as e:
        print(f"Error during conversion: {e}")

# Example usage
odt_path = "/Users/iyena/hwpx_parser/hwpx/output.odt"  # Input ODT file
pdf_output_dir = "/Users/iyena/hwpx_parser/hwpx/pdf_output"  # PDF output directory
hwpx_output_dir = "/Users/iyena/hwpx_parser/hwpx/hwpx_output"  # HWPX output directory

odt_to_hwpx(odt_path, pdf_output_dir, hwpx_output_dir)


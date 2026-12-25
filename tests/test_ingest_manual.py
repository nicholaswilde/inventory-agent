import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from scripts.ingest_manual import (
    compress_pdf_if_large,
    download_or_copy_manual,
    extract_appliance_data,
    format_cheat_sheet,
    ingest_manual,
    resolve_download_url,
)

SAMPLE_MANUAL_TEXT = """
OWNER'S MANUAL
DRYER
ENGLISH
DL*X780**E / DL*X788**E / DE*X790**E
MFL70442689 www.lg.com
Copyright © 2024 LG Electronics Inc.

SPECIFICATIONS
Model: DL*X780**E / DL*X788**E / DE*X790**E
Dimensions (Width X Depth X Height): 27'' X 29 1/2'' X 44 1/2''
Capacity: 7.3 cu.ft.
Net Weight: Gas : 129.8 lb / Electric : 124.8 lb

Accessories:
a Drying Rack (No. 3750EL001C)
b Side vent kit (Kit No. 383EEL9001B)

TROUBLESHOOTING
Error Messages
tE1 through tE7: Temperature sensor failure. Turn off and call service.
PS: Power cord is connected incorrectly.
d80, d90, d95: Exhaust system is too long or has too many turns/restrictions.
bIGf: More Time button was pressed for big item.
"""


def test_resolve_download_url():
    gdrive_sharing = "https://drive.google.com/file/d/1aH0KA3Ohw2L1Tu2YpIxv8KTJpDz02sFV/view?usp=sharing"
    direct = resolve_download_url(gdrive_sharing)
    assert "id=1aH0KA3Ohw2L1Tu2YpIxv8KTJpDz02sFV" in direct
    assert "export=download" in direct

    normal_url = "https://example.com/manual.pdf"
    assert resolve_download_url(normal_url) == normal_url


def test_extract_appliance_data():
    data = extract_appliance_data(SAMPLE_MANUAL_TEXT)
    assert data["manufacturer"].upper() == "LG"
    assert "DRYER" in data["appliance_type"].upper()
    assert "DL*X780**E" in data["model_number"]
    assert data["manual_number"] == "MFL70442689"
    assert "7.3" in data["capacity"]
    assert "27''" in data["dimensions"]
    assert len(data["error_codes"]) >= 3
    assert any("d80" in err["code"] for err in data["error_codes"])
    assert any("3750EL001C" in acc for acc in data["accessories"])


def test_format_cheat_sheet():
    data = {
        "manufacturer": "LG",
        "appliance_type": "Dryer",
        "name": "LG Dryer",
        "model_number": "DL*X780**E",
        "manual_number": "MFL70442689",
        "capacity": "7.3 cu. ft.",
        "dimensions": "27\" W x 29.5\" D x 44.5\" H",
        "accessories": ["Drying Rack (No. 3750EL001C)"],
        "error_codes": [
            {"code": "tE1", "meaning": "Temp sensor failure", "action": "Call service"},
            {"code": "d80", "meaning": "Vent blocked 80%", "action": "Clean duct"},
        ],
        "homebox_id": "mock-12345",
        "manual_path": "images/processed/test.pdf",
    }
    markdown = format_cheat_sheet(data)
    assert "# LG Dryer" in markdown
    assert "mock-12345" in markdown
    assert "3750EL001C" in markdown
    assert "d80" in markdown


def test_download_or_copy_manual_local(tmp_path):
    src_file = tmp_path / "sample.pdf"
    src_file.write_bytes(b"%PDF-1.6 dummy")
    dest_dir = tmp_path / "processed"

    dest_file = download_or_copy_manual(str(src_file), dest_dir=dest_dir)
    assert dest_file.exists()
    assert dest_file.read_bytes() == b"%PDF-1.6 dummy"
    assert dest_file.parent == dest_dir


def test_ingest_manual_dry_run(tmp_path):
    pdf_path = tmp_path / "test_manual.pdf"
    pdf_path.write_bytes(b"%PDF-1.6 dummy")

    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_MANUAL_TEXT):
        result = ingest_manual(
            source=str(pdf_path),
            output_dir=tmp_path / "appliances",
            processed_dir=tmp_path / "processed",
            dry_run=True,
        )

    assert result["dry_run"] is True
    assert result["entity"]["manufacturer"] == "LG"
    cheat_sheet = tmp_path / "appliances" / "lg-dryer.md"
    assert cheat_sheet.exists()
    assert "d80" in cheat_sheet.read_text()


def test_ingest_manual_model_override(tmp_path):
    pdf_path = tmp_path / "test_manual.pdf"
    pdf_path.write_bytes(b"%PDF-1.6 dummy")

    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_MANUAL_TEXT):
        result = ingest_manual(
            source=str(pdf_path),
            output_dir=tmp_path / "appliances",
            processed_dir=tmp_path / "processed",
            dry_run=True,
            model_override="JT5500SF5SS",
            name_override="GE Double Wall Oven",
        )

    assert result["entity"]["model_number"] == "JT5500SF5SS"
    assert result["entity"]["name"] == "GE Double Wall Oven"
    cheat_sheet = tmp_path / "appliances" / "ge-double-wall-oven.md"
    assert cheat_sheet.exists()
    assert "JT5500SF5SS" in cheat_sheet.read_text()

    # Test washer model override
    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_WASHER_TEXT):
        res_washer = ingest_manual(
            source=str(pdf_path),
            output_dir=tmp_path / "appliances",
            processed_dir=tmp_path / "processed",
            dry_run=True,
            model_override="WT7800CW",
        )
    assert res_washer["entity"]["model_number"] == "WT7800CW"
    assert "5.5 cu. ft." in res_washer["entity"]["capacity"]
    assert "132.3 lb" in res_washer["entity"]["weight"]


def test_ingest_manual_homebox_integration(tmp_path):
    pdf_path = tmp_path / "test_manual.pdf"
    pdf_path.write_bytes(b"%PDF-1.6 dummy")

    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_MANUAL_TEXT), \
         patch("scripts.ingest_manual.hbctl_client.upsert_item", return_value={"id": "hb-entity-999", "name": "LG Dryer", "action": "created"}) as mock_upsert, \
         patch("scripts.ingest_manual.hbctl_client.get_item", return_value={}):

        result = ingest_manual(
            source=str(pdf_path),
            output_dir=tmp_path / "appliances",
            processed_dir=tmp_path / "processed",
            dry_run=False,
        )

    assert result["homebox_id"] == "hb-entity-999"
    mock_upsert.assert_called_once()
    assert mock_upsert.call_args.kwargs["match_by"] == ["model", "name"]
    assert mock_upsert.call_args.kwargs["match_mode"] == "contains"
    assert mock_upsert.call_args.kwargs["on_match"] == "attach-only"
    assert mock_upsert.call_args.kwargs["attach"] == [result["entity"]["manual_path"]]


SAMPLE_REFRIGERATOR_TEXT = """
OWNER'S MANUAL
REFRIGERATOR
LRDCS2603*
MFL67851408 www.lg.com

Product Specifications
*The appearance and specifications listed in this manual may vary due to constant product improvements.
Electrical requirements: 115 V, 60 Hz
Min. / Max. water pressure: 20 - 120 psi (138 - 827 kPa)
                  Model LRDCS2603*
Description   Standard-depth, bottom freezer
Net weight    226 lb (102.5 kg)

Dimensions and Clearances
- Dimension/Clearance model
A Depth without Handle 34” (864 mm)
B Width 32 4/5” (833 mm)
C Height to Top of Case 68 1/2” (1740 mm)
D Height to Top of Hinge 69 4/5” (1774 mm)
G Depth with Handle 35” (889 mm)

Water Filter
Use replacement cartridge: LT1000P, LT1000PC or LT1000PCS
Model: LT1000P, LT1000PC, LT1000PCS
NSF System Trade Name Code: MDJ64844601

Display Mode (For Store Use Only)
When activated, OFF is displayed on the control panel.

TROUBLESHOOTING
1-800-243-0000 U.S.A.
1-888-542-2623 CANADA
800-980-2973. You must include in the opt out e-mail or provide by telephone: (a) your name and address;
2,4-D 210.0 ug/L
"""


def test_extract_refrigerator_data():
    data = extract_appliance_data(SAMPLE_REFRIGERATOR_TEXT)
    assert data["manufacturer"] == "LG"
    assert "Refrigerator" in data["appliance_type"]
    assert "226 lb" in data["weight"]
    assert "32 4/5" in data["dimensions"] or "833 mm" in data["dimensions"]
    assert "69 4/5" in data["dimensions"] or "1774 mm" in data["dimensions"]
    assert any("LT1000P" in acc for acc in data["accessories"])
    assert not any("800-" in err["code"] for err in data["error_codes"])
    assert not any("2,4" in err["code"] for err in data["error_codes"])
    assert any("OFF" in err["code"] for err in data["error_codes"])


SAMPLE_WASHER_TEXT = """
OWNER'S MANUAL
WASHING MACHINE
WT7800C* / WT7880H*A / WT7900H*A
MFL68267065 www.lg.com

Product Specifications
Model    WT7800C* / WT7880H*A / WT7900H*A
Electrical Requirements  120 V~, 60 Hz
Dimensions (Width X Depth X Height) 27" X 28 3/8" X 44 1/2" (68.6 cm X 72.1 cm X 113 cm)
Maximum Depth with Lid Open  57 1/4” (145.3 cm)
Net Weight  132.3 lb (60 kg)
Maximum Spin Speed  950 RPM

Error Messages
UE  UNBALANCE ERROR
IE  INLET ERROR
OE  WATER OUTLET ERROR
dE  LID ERROR
tcL TUB CLEAN ALARM
"""


def test_extract_washer_data():
    data = extract_appliance_data(SAMPLE_WASHER_TEXT)
    assert data["manufacturer"] == "LG"
    assert "Washer" in data["appliance_type"] or "Washing Machine" in data["appliance_type"]
    assert "27\"" in data["dimensions"] or "68.6" in data["dimensions"]
    assert "132.3 lb" in data["weight"]
    assert "5.5 cu. ft." in data["capacity"]
    assert any("UE" in err["code"] for err in data["error_codes"])
    assert any("IE" in err["code"] for err in data["error_codes"])
    assert any("OE" in err["code"] for err in data["error_codes"])
    assert not any("LOCKED" in err["code"] for err in data["error_codes"])


def test_compress_pdf_if_large(tmp_path):
    small_file = tmp_path / "small.pdf"
    small_file.write_bytes(b"%PDF-1.4 dummy content")
    result = compress_pdf_if_large(small_file, max_bytes=1000)
    assert result == small_file

    # Mock large file
    large_file = tmp_path / "large.pdf"
    large_file.write_bytes(b"%PDF-1.4 large content " * 100)
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        compressed_target = tmp_path / "large_compressed.pdf"
        compressed_target.write_bytes(b"%PDF-1.4 compressed")
        res_large = compress_pdf_if_large(large_file, max_bytes=10)
        assert res_large == compressed_target


SAMPLE_MICROWAVE_TEXT = """
Operating Instructions
Microwave Oven
Household Use Only
Model No. NN-SD945S / NN-SD975S / NN-SD745S
Panasonic

Specifications
Power Source: 120 V, 60 Hz
Cooking Power: 1,250 W
Outside Dimensions (W x H x D): 23 7⁄8” x 14” x 19 15⁄16”
Net Weight: Approx. 36.8 lbs (16.7 kg)

Trim Kit Information
27" Trim Kit: NN-TK922S
30" Trim Kit: NN-TK932S

Troubleshooting
The word “LOCK” appears in the display: The CHILD SAFETY LOCK was activated.
The oven stops cooking and “H00“, “H97” or “H98” appears: The oven's power supply has failed.
“DEMO MODE PRESS ANY KEY” or “D” appears in the display: Demo mode was selected On.
"""


def test_extract_microwave_data():
    data = extract_appliance_data(SAMPLE_MICROWAVE_TEXT)
    assert data["manufacturer"] == "Panasonic"
    assert "Microwave" in data["appliance_type"]
    assert "23 7⁄8" in data["dimensions"] or "14”" in data["dimensions"] or "14\"" in data["dimensions"]
    assert "36.8 lbs" in data["weight"] or "16.7 kg" in data["weight"]
    assert any("LOCK" in err["code"] for err in data["error_codes"])
    assert any("H97" in err["code"] or "H00" in err["code"] for err in data["error_codes"])
    assert any("DEMO" in err["code"] for err in data["error_codes"])
    assert not any("OFF (Display / Demo Mode)" in err["code"] for err in data["error_codes"])
    assert any("NN-TK922S" in acc for acc in data["accessories"])


def test_ingest_manual_generic_pdf_renaming_and_model_overrides(tmp_path):
    from scripts.ingest_manual import ingest_manual

    input_pdf = tmp_path / "manual.pdf"
    input_pdf.write_bytes(b"%PDF-1.4 fake")

    out_dir = tmp_path / "appliances"
    proc_dir = tmp_path / "processed"

    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_MICROWAVE_TEXT):
        res = ingest_manual(
            source=str(input_pdf),
            output_dir=out_dir,
            processed_dir=proc_dir,
            dry_run=True,
            model_override="NN-SD745S",
        )
        assert res["dry_run"] is True
        assert res["entity"]["capacity"] == "1.6 cu. ft."
        assert Path(res["entity"]["manual_path"]).name.endswith("_Manual.pdf")

    # Test WT7800 model override
    input_pdf2 = tmp_path / "washer.pdf"
    input_pdf2.write_bytes(b"%PDF-1.4 fake")
    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_WASHER_TEXT):
        res = ingest_manual(
            source=str(input_pdf2),
            output_dir=out_dir,
            processed_dir=proc_dir,
            dry_run=True,
            model_override="WT7800CW",
        )
        assert res["entity"]["capacity"] == "5.5 cu. ft. (Mega Capacity)"

    # Test 2603 model override
    input_pdf3 = tmp_path / "fridge.pdf"
    input_pdf3.write_bytes(b"%PDF-1.4 fake")
    with patch("scripts.ingest_manual.run_pdf_extraction", return_value=SAMPLE_REFRIGERATOR_TEXT):
        res = ingest_manual(
            source=str(input_pdf3),
            output_dir=out_dir,
            processed_dir=proc_dir,
            dry_run=True,
            model_override="LRDCS2603S",
        )
        assert res["entity"]["capacity"] == "25.5 cu. ft. (26 cu. ft. class)"


def test_ingest_manual_main_cli(capsys):
    from scripts.ingest_manual import main

    with patch("sys.argv", ["ingest_manual.py", "http://example.com/manual.pdf", "--dry-run"]), \
         patch("scripts.ingest_manual.ingest_manual", return_value={"entity": {"name": "Microwave"}, "homebox_id": "dry-run", "cheat_sheet": "appliances/microwave.md"}):
        main()
        out = capsys.readouterr().out
        assert "Successfully ingested Microwave" in out

    with patch("sys.argv", ["ingest_manual.py", "http://example.com/manual.pdf"]), \
         patch("scripts.ingest_manual.ingest_manual", side_effect=ValueError("invalid source")), \
         pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_download_or_copy_manual_url_and_missing(tmp_path):
    from scripts.ingest_manual import download_or_copy_manual
    proc_dir = tmp_path / "proc"

    mock_resp = MagicMock()
    mock_resp.iter_content.return_value = [b"chunk1", b"chunk2"]
    mock_resp.raise_for_status.return_value = None

    with patch("requests.get", return_value=mock_resp):
        out_file = download_or_copy_manual("https://example.com/docs/appliance_manual.pdf", proc_dir)
        assert out_file.name == "appliance_manual.pdf"
        assert out_file.read_bytes() == b"chunk1chunk2"

    # Test SSLError fallback
    import requests
    mock_resp2 = MagicMock()
    mock_resp2.iter_content.return_value = [b"chunk_ssl"]
    mock_resp2.raise_for_status.return_value = None
    with patch("requests.get", side_effect=[requests.exceptions.SSLError("cert error"), mock_resp2]) as mock_get:
        out_file2 = download_or_copy_manual("https://techinfo.example.com/manual.pdf", proc_dir)
        assert out_file2.read_bytes() == b"chunk_ssl"
        assert mock_get.call_count == 2
        assert mock_get.call_args_list[1].kwargs.get("verify") is False

    with pytest.raises(FileNotFoundError):
        download_or_copy_manual(str(tmp_path / "does_not_exist.pdf"), proc_dir)


def test_run_pdf_extraction_lit_and_pdftotext(tmp_path):
    from scripts.ingest_manual import run_pdf_extraction
    pdf = tmp_path / "dummy.pdf"
    pdf.write_bytes(b"dummy")

    # 1. lit --no-ocr direct text succeeds
    def mock_subp_lit_no_ocr(cmd, *args, **kwargs):
        if cmd[0] == "lit" and "--no-ocr" in cmd:
            return MagicMock(returncode=0, stdout="lit direct text")
        return MagicMock(returncode=1, stdout="")

    with patch("subprocess.run", side_effect=mock_subp_lit_no_ocr):
        assert run_pdf_extraction(pdf) == "lit direct text"

    # 2. lit --no-ocr returns empty, falls back to lit built-in OCR
    def mock_subp_lit_ocr(cmd, *args, **kwargs):
        if cmd[0] == "lit" and "--no-ocr" in cmd:
            return MagicMock(returncode=0, stdout="")
        if cmd[0] == "lit" and "--no-ocr" not in cmd:
            return MagicMock(returncode=0, stdout="lit ocr fallback text")
        return MagicMock(returncode=1, stdout="")

    with patch("subprocess.run", side_effect=mock_subp_lit_ocr):
        assert run_pdf_extraction(pdf) == "lit ocr fallback text"

    # 3. lit fails entirely, pdftotext succeeds
    def mock_subp_pdftotext(cmd, *args, **kwargs):
        if cmd[0] == "lit":
            return MagicMock(returncode=1, stdout="")
        if cmd[0] == "pdftotext":
            return MagicMock(returncode=0, stdout="pdftotext extracted text")
        return MagicMock(returncode=1, stdout="")

    with patch("subprocess.run", side_effect=mock_subp_pdftotext):
        assert run_pdf_extraction(pdf) == "pdftotext extracted text"

    # 4. Both fail
    with patch("subprocess.run", return_value=MagicMock(returncode=1, stdout="")):
        assert run_pdf_extraction(pdf) == ""


def test_compress_pdf_if_large_gs_error(tmp_path):
    from scripts.ingest_manual import compress_pdf_if_large
    large_pdf = tmp_path / "large.pdf"
    large_pdf.write_bytes(b"A" * 100)

    with patch("subprocess.run", side_effect=FileNotFoundError):
        res = compress_pdf_if_large(large_pdf, max_bytes=50)
        assert res == large_pdf


def test_extract_scotch_thermal_laminator():
    sample = """
User Manual of Product 1:
Scotch Thermal Laminator, 2 Roller System for a Professional Finish (TL901X)
Thermal Laminator TL901X USER MANUAL

SPECIFICATIONS
Laminating Speed   13.5 in/min
Nominal Weight Poids nominal 2.4 lb.
Number of Rollers  2
Entry Width        9.5 in.
Power Requirements 120 VAC / 60Hz / 300W / 2.5A
Maximum Thickness  0.015 in.
Ready Time         3-4 min
34-8724-4757-7
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Scotch"
    assert data["appliance_type"] == "Thermal Laminator"
    assert "TL901X" in data["model_number"]
    assert "Scotch Thermal Laminator" in data["name"]
    assert "9.5" in data["capacity"] or "9.5" in data["dimensions"]
    assert data["weight"] == "2.4 lb."
    assert data["manual_number"] == "34-8724-4757-7"


def test_resolve_issue_source_success():
    from scripts.ingest_manual import resolve_issue_source
    mock_issue = {
        "number": 6,
        "title": "[appliance] Weber SmokeFire",
        "body": "![Smokefire-EX4-EX6-Owners-Guide.pdf](https://github.com/user-attachments/files/32426804/Smokefire-EX4-EX6-Owners-Guide.pdf)\n\n",
        "comments": [],
    }
    with patch("subprocess.run", return_value=MagicMock(returncode=0, stdout=json.dumps(mock_issue))):
        pdf_url, title, issue_num = resolve_issue_source("#6")
        assert pdf_url == "https://github.com/user-attachments/files/32426804/Smokefire-EX4-EX6-Owners-Guide.pdf"
        assert title == "Weber SmokeFire"
        assert issue_num == 6

    mock_hardware_issue = {
        "number": 12,
        "title": "[hardware]: VEVOR 1.1 Gallon Water Distiller",
        "body": "![vevor.pdf](https://github.com/user-attachments/files/34196130/vevor.pdf)",
        "comments": [],
    }
    with patch("subprocess.run", return_value=MagicMock(returncode=0, stdout=json.dumps(mock_hardware_issue))):
        pdf_url, title, issue_num = resolve_issue_source("#12")
        assert title == "VEVOR 1.1 Gallon Water Distiller"
        assert issue_num == 12


def test_resolve_issue_source_no_pdf():
    from scripts.ingest_manual import resolve_issue_source
    mock_issue = {
        "number": 7,
        "title": "[appliance] Scotch thermal laminator",
        "body": "",
        "comments": [],
    }
    with patch("subprocess.run", return_value=MagicMock(returncode=0, stdout=json.dumps(mock_issue))):
        with pytest.raises(ValueError, match="No PDF manual URL found in GitHub issue #7"):
            resolve_issue_source("7")


def test_resolve_issue_source_invalid_ref():
    from scripts.ingest_manual import resolve_issue_source
    with pytest.raises(ValueError, match="Invalid GitHub issue reference"):
        resolve_issue_source("no-numbers-here")


def test_resolve_issue_source_gh_error():
    from scripts.ingest_manual import resolve_issue_source
    with patch("subprocess.run", return_value=MagicMock(returncode=1, stderr="Not found")):
        with pytest.raises(RuntimeError, match="Failed to fetch issue #99"):
            resolve_issue_source(99)


def test_ingest_manual_from_issue_ref(tmp_path):
    mock_issue = {
        "number": 6,
        "title": "[appliance] Weber SmokeFire",
        "body": "![Smokefire.pdf](https://example.com/Smokefire.pdf)",
        "comments": [],
    }
    with patch("subprocess.run", return_value=MagicMock(returncode=0, stdout=json.dumps(mock_issue))), \
         patch("scripts.ingest_manual.download_or_copy_manual") as mock_dl, \
         patch("scripts.ingest_manual.run_pdf_extraction", return_value="WEBER SMOKEFIRE GRILL"), \
         patch("scripts.ingest_manual.extract_appliance_data", return_value={"name": "Weber SmokeFire", "model_number": "EX4", "error_codes": [], "accessories": []}):

        mock_pdf = tmp_path / "Smokefire_Manual.pdf"
        mock_pdf.write_bytes(b"%PDF dummy")
        mock_dl.return_value = mock_pdf

        res = ingest_manual(
            source="#6",
            output_dir=tmp_path / "appliances",
            processed_dir=tmp_path / "processed",
            dry_run=True,
        )
        assert res["entity"]["name"] == "Weber SmokeFire"
        assert Path(res["cheat_sheet"]).exists()


def test_extract_weber_smokefire():
    sample = """
Weber SmokeFire
EX4
Wood Pellet Barbecue EX6
OWNER’S MANUAL
53524

Large Hopper
The large capacity hopper holds an entire 9kg (20 pound) bag of pellets.

Error Code  Cause                     Solution
E1        Auger Jam              Auger jam has been detected.
E2        Fan Error              Fan error detected.
E3        Barbecue Flame is Out  Flame out procedure.
E4        Communication Failure  Communication error.
E5        Barbecue is too Hot    Over temperature.
E6        Start Up Failure       Glow plug issue.
E7        Motor Failure          Drive motor failure.
E8        Thermocouple Error     Temperature probe.
E9        Low Fuel Detection     Low fuel error.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Weber"
    assert "Grill" in data["appliance_type"] or "Barbecue" in data["appliance_type"]
    assert "EX4" in data["model_number"] and "EX6" in data["model_number"]
    assert "20" in data["capacity"] or "9kg" in data["capacity"]
    assert any("E1" in err["code"] for err in data["error_codes"])
    assert any("E6" in err["code"] for err in data["error_codes"])
    assert data["manual_number"] == "53524"


def test_extract_roborock():
    sample = """
Roborock Q7 Max+
Robotic Vacuum Cleaner User Manual
Read this user manual with diagrams carefully before using
this product and store it properly for future reference.

Errors
Error 1: LiDAR turret or laser blocked. Check for obstruction and retry.
Error 2: Bumper stuck. Clean it and lightly tap to release it.
Error 3: Wheels suspended. Move robot and restart.
Error 5: Main brush jammed. Clean main brush and bearings.
Error 18: Fan error. Reset robot.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Roborock"
    assert "Vacuum" in data["appliance_type"]
    assert "Q7 Max+" in data["model_number"]
    assert any("Error 1" in err["code"] or "1" in err["code"] for err in data["error_codes"])
    assert any("Error 5" in err["code"] or "5" in err["code"] for err in data["error_codes"])


def test_extract_dyson_v10():
    sample = """
User manual
The D y son cordles s vacuum drops into the wall-mounte d charging dock.
Motorbar™ cleaner head
Fluffy™ cleaner head brush bar
Hair screw tool
S V12 J N.0 0 0 0 0 P N.0 0 0 0 0 0 - 0 0 - 0 0
B at ter y LEDs
B at ter y fault. One flashing re d LED.
Charger fault. One light flashing alter-
Clearing blockages
Washing filter
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Dyson"
    assert "Vacuum" in data["appliance_type"]
    assert "SV12" in data["model_number"]
    assert any("Battery Fault" in err["code"] or "Battery" in err["code"] for err in data["error_codes"])


def test_extract_broan_pm390():
    sample = """
BROAN PM390
Owner's Manual
PM390 SERIES
POWER MODULE
Range Hood
Grease Filter
Non-Ducted Filter Kit B08999040
Blower Assembly B06002125
Light Switch B03295081
40 Watt Max Candelabra Bulbs
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Broan"
    assert "Range Hood" in data["appliance_type"]
    assert "PM390" in data["model_number"]
    assert any("B08999040" in acc or "Grease Filter" in acc for acc in data["accessories"])
    assert any("Candelabra" in acc or "Blower" in acc for acc in data["accessories"])


def test_extract_schlage_encode_plus():
    sample = """
Schlage deadbolt
Start here! Visit alle.co/encodeplus
Touchscreen
Communication Icon
Low Battery Icon
Lock Button and “X” Icon
Apple HomeKit
47360452 Rev. 07/21-b
BE499WB
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Schlage"
    assert "Deadbolt" in data["appliance_type"] or "Lock" in data["appliance_type"]
    assert "BE499WB" in data["model_number"]
    assert "47360452" in data["manual_number"]
    assert any("Low Battery" in err["code"] or "Battery" in err["code"] for err in data["error_codes"])
    assert any("AA" in acc or "Battery" in acc or "Key" in acc for acc in data["accessories"])


def test_create_homebox_entity_matches_partial_model(tmp_path):
    from scripts.ingest_manual import create_homebox_entity

    dummy_pdf = tmp_path / "manual.pdf"
    dummy_pdf.write_bytes(b"%PDF-1.4 test")
    compressed_pdf = tmp_path / "manual_compressed.pdf"
    compressed_pdf.write_bytes(b"%PDF-1.4 small")

    data = {
        "name": "Schlage Smart Deadbolt Lock",
        "model_number": "BE499WB",
        "manufacturer": "Schlage",
    }

    with patch("scripts.ingest_manual.compress_pdf_if_large", return_value=compressed_pdf), \
         patch(
             "scripts.ingest_manual.hbctl_client.upsert_item",
             return_value={"id": "eeac5cf2-dadd-4ce5-b94c-137c9a01fd8d", "action": "attached"},
         ) as mock_upsert, \
         patch("scripts.ingest_manual.hbctl_client.get_item", return_value={}):
        entity_id = create_homebox_entity(data, dummy_pdf)
        assert entity_id == "eeac5cf2-dadd-4ce5-b94c-137c9a01fd8d"
        mock_upsert.assert_called_once()
        assert mock_upsert.call_args.kwargs["match_by"] == ["model", "name"]
        assert mock_upsert.call_args.kwargs["match_mode"] == "contains"
        assert mock_upsert.call_args.kwargs["on_match"] == "attach-only"
        assert mock_upsert.call_args.kwargs["attach"] == [f"{compressed_pdf}=manual.pdf"]
        assert not compressed_pdf.exists()


def test_extract_sunny_rower():
    sample = """
MAGNETIC ROWING MACHINE
       SF-RW5515
      USER MANUAL

support@sunnyhealthfitness.com or 1-877-90SUNNY (877-907-8669)
Sunny Health and Fitness

9. The maximum weight capacity of this unit is 250 lbs (110 kgs).

EXERCISE COMPUTER
BATTERY: This computer uses two AAA batteries.
SPECIFICATIONS:
                SCAN          Every 6 seconds
                TIME          0:00~99:59 (Minute: Second)
FUNCTIONS       COUNT         0~9999 Count
                CALORIES      0.0~9999 Kcal
                TOTAL COUNT   0~9999 Count
BATTERY TYPE                  (2) Two AAA or UM-4

PARTS LIST:
13     Computer                      TZ-1128             1
14     Tension Control Knob                              1
45-1   Sensor Wire                                       1
47     Knob                            M12               1
49L    Left Pedal                                        1
49R    Right Pedal                                       1
50     Pedal Strap                                       2
60     Pull Pin                        Φ8*100*105        1
62     Sliding Rail                                      1
71     Seat                            DDPU986           1

Version 7.9
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Sunny Health & Fitness"
    assert "Rowing Machine" in data["appliance_type"] or "Rower" in data["appliance_type"]
    assert "SF-RW5515" in data["model_number"]
    assert data["manual_number"] == "Version 7.9"
    assert any("250 lbs" in val for val in [data.get("weight", ""), data.get("capacity", "")])
    assert any("Computer" in acc or "TZ-1128" in acc for acc in data["accessories"])
    assert any("Seat" in acc or "Pedal" in acc for acc in data["accessories"])
    assert any("Display" in err["code"] or "Battery" in err["code"] or "Stroke" in err["code"] for err in data["error_codes"])


def test_extract_star_patio_heater():
    sample = """
Instruction Manual
Electric Patio Heater
ZHQ1566-AT

Star Patio Electric Halogen Patio Heater
Ratings: 120V~ 60Hz
Power consumption: 1500 W
Insulation: class I

To operate the heater on 1500W, pull the Switch Cord once.
Fix the heater with Φ3.5*14 screw 2pcs.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Star Patio"
    assert "Patio Heater" in data["appliance_type"] or "Heater" in data["appliance_type"]
    assert "ZHQ1566" in data["model_number"]
    assert "1500" in data["capacity"]
    assert any("Screw" in acc or "Halogen" in acc or "Base" in acc for acc in data["accessories"])
    assert any("Heat" in err["code"] or "Power" in err["code"] or "Tip" in err["code"] for err in data["error_codes"])


def test_resolve_download_url_manuals_plus():
    from scripts.ingest_manual import resolve_download_url
    url = "https://manuals.plus/asin/B0F8BPY28J"
    resolved = resolve_download_url(url)
    assert resolved.endswith(".pdf")
    assert "thdstatic" in resolved or "pdf" in resolved


def test_extract_chefman_turbofry_air_fryer():
    sample = """
User Manual of Product 1:
CHEFMAN Small Air Fryer Healthy Cooking, 3.6 Qt, Nonstick,
User Friendly and Dual Control Temperature, w/ 60 Minute
Timer & Auto Shutoff, Dishwasher Safe Basket, Matte Black,
Cookbook Included

RJ38-V3-DC35 / TurboFry Air Fryer
Quick Start Guide

Pull out the basket. Put food in the basket.
Use a sponge and warm, soapy water to wash the inside and outside of the basket and tray.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Chefman"
    assert "Air Fryer" in data["appliance_type"]
    assert "RJ38-V3-DC35" in data["model_number"]
    assert "3.6" in data["capacity"]
    assert any("Basket" in acc or "Tray" in acc for acc in data["accessories"])
    assert any("Turn On" in err["code"] or "Power" in err["code"] or "Smoke" in err["code"] for err in data["error_codes"])
    assert not any(err["code"] in ["1/4", "RJ38-V3"] for err in data["error_codes"])


def test_extract_nest_protect_wired():
    sample = """
Nest Protect (Wired 120V ~ 60Hz)
Smoke and carbon monoxide alarm
User’s Guide

Nest Protect - Wired 120V (model numbers 05C and 06C)
(Wired) - Model number 06C.
120V AC pure sine wave, 60Hz 0.1A circuit.
5.3 in (13.4 cm) x 1.5 in (3.85 cm)

“THE SENSORS HAVE FAILED IN THE [ROOM]” - YELLOW pulses. Clean according to instructions.
“THE BATTERY IS LOW IN THE [ROOM]” - YELLOW pulses. Change the batteries.
Nest Protect has tested its sensors.
3 AA Energizer Ultimate Lithium (L91)
"""
    data = extract_appliance_data(sample)
    assert "Nest" in data["manufacturer"]
    assert "Smoke" in data["appliance_type"] and ("CO" in data["appliance_type"] or "Carbon Monoxide" in data["appliance_type"])
    assert "06C" in data["model_number"]
    assert any("Lithium" in acc or "Battery" in acc for acc in data["accessories"])
    assert any("Sensor" in err["code"] or "Battery" in err["code"] for err in data["error_codes"])


def test_extract_honda_accord_manual():
    sample = """
2000 Accord Sedan Online Reference Owner's Manual
Honda Motor Co., Ltd.
Malfunction Indicator Lamp (Check Engine Light): Comes on when there is a problem with the emissions control systems.
Low Oil Pressure Indicator: Light comes on when the engine oil pressure drops critically low.
Brake System Indicator: Parking brake is on or brake fluid level is low.
Anti-lock Brake System (ABS) Indicator: Malfunction in the ABS.
Recommended Engine Oil: API Service SJ Energy Conserving oil, 5W-30 or 5W-20.
Headlights: High beam 9005 (HB3), Low beam 9006 (HB4).
Capacities: Fuel tank: 17.1 US gal (64.7 l).
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Honda"
    assert "Accord" in data["name"]
    assert "2000" in data["name"] or "2000" in data["model_number"]
    assert any("Check Engine" in err["code"] or "Oil Pressure" in err["code"] for err in data["error_codes"])
    assert any("Oil" in acc or "9006" in acc or "Bulb" in acc for acc in data["accessories"])


def test_extract_vevor_water_distiller():
    sample = """
INSTRUCTION MANUAL WATER DISTILLER
VEVOR
Product Name: Water distiller
Rated voltage: 110-120V
Rated frequency: 50-60Hz
Rated power: 750W
Max capacity: 4.0L
Amount of distillation: 1L/h

Packing instructions:
Water distiller
Power cord
Water outlet
Citric acid cleaner
Active carbon
Glass bottle

Common exceptions and handing:
Undistilled water drops out
The amount of water distilled each time is not enough
The head assembly water boiling process shaking or water overflow
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "VEVOR"
    assert "Distiller" in data["appliance_type"]
    assert "YMK40101" in data["model_number"]
    assert "4.0" in data["capacity"] or "4.0L" in data["capacity"] or "1.1" in data["capacity"]
    assert any("Citric Acid" in acc or "Carbon" in acc or "Bottle" in acc for acc in data["accessories"])
    assert any("Undistilled Water" in err["code"] or "Amount of Distilled Water" in err["code"] for err in data["error_codes"])


def test_extract_force_of_nature():
    sample = """
TIPS FOR SPARKLING CLEAN, ODOR-FREE Results.
One cleaner ENDLESS USES
Force of Nature
QUICK START GUIDE
What's in your box
+ Electrolyzer Appliance
+ Spray Bottle
+ Power Cord
+ Activator Capsules
+ Quick Start Guide
+ User Manual

How to MAKE YOUR CLEANER
Fill to the line on the back of the appliance with cool water.
Ensure the rubber cover is covering the power jack on the back of the Electrolyzer.
Plug the power cord into the Electrolyzer and into the outlet.
Squeeze in the full contents of one Activator Capsule.
Wait 10 seconds for the solution to disperse.
Press the start button on the front of the Electrolyzer once.
Blue lights will begin pulsing, then will transition to green.
The cleaner will be ready after the light ring is completely green, in about 6-8 minutes.
Unplug the Electrolyzer and pour your cleaner into the spray bottle.

Electrolyzer Color Light Codes
BLUE: Your cleaner is being made.
GREEN: Your cleaner is ready.
YELLOW: Your cleaner has two days remaining.
HALF RED: Make sure you filled the Electrolyzer up to the line with water and one Capsule, waited 10 seconds after adding the Capsule, and that you're using the right power cord.
RED: Your cleaner has expired or the electrolyzing process did not properly complete.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Force of Nature"
    assert "Electrolyzer" in data["appliance_type"] or "Cleaner" in data["appliance_type"]
    assert "12 oz" in data["capacity"] or "12" in data["capacity"]
    assert "EPA" in data["model_number"] or "Starter Kit" in data["model_number"] or "Electrolyzer" in data["model_number"]
    assert any("Activator Capsule" in acc or "Spray Bottle" in acc for acc in data["accessories"])
    assert any("Blue" in err["code"] or "Red" in err["code"] or "HALF RED" in err["code"].upper() for err in data["error_codes"])


def test_extract_eufy_robovac_g30():
    sample = """
RoboVac
G30 (T2250)
G30 Edge (T2251)
G30 Verge (T2252)
G30 Hybrid (T2253)
Owner's Manual
T2250/T2251/T2252/T2253 51005003796 V02

Use Your RoboVac with the eufy Clean App
Specifications
Input 19V 0.6A
Battery Voltage 14.4 V
Power Consumption 40 W
Battery Type Li-ion 2600mAh
Dust Collector Capacity: G30 (T2250) & G30 Edge (T2251) & G30 Verge (T2252): 600ml; G30 Hybrid (T2253): 450ml
Water Tank: 130ml
Cleaning Time: Max. 100 mins
Charging Time: 300 - 360 min

Voice Alert
Error 1: Front bumper stuck.
Error 2: Wheel stuck.
Error S8: Path Tracking Sensor Error.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Eufy"
    assert "Vacuum" in data["appliance_type"]
    assert data["name"] == "RoboVac G30"
    assert "T2251" in data["model_number"]
    assert "T2250" in data["model_number"]
    assert "51005003796 V02" in data["manual_number"]
    assert "600 ml" in data["capacity"]
    assert any("Unibody Filter" in acc for acc in data["accessories"])
    assert any(err["code"] == "Error 1" for err in data["error_codes"])
    assert any(err["code"] == "Error S8" for err in data["error_codes"])


def test_download_or_copy_manual_url_encoded_local_path(tmp_path):
    src = tmp_path / "RoboVac G30.pdf"
    src.write_bytes(b"%PDF-1.4 dummy")
    encoded = str(tmp_path / "RoboVac%20G30.pdf")
    out_dir = tmp_path / "out"
    copied = download_or_copy_manual(encoded, dest_dir=out_dir)
    assert copied.exists()
    assert copied.parent == out_dir
    assert copied.name == "RoboVac G30.pdf"


def test_run_pdf_extraction_falls_back_to_ocr_on_trivial_page_marker(tmp_path):
    from scripts.ingest_manual import run_pdf_extraction

    pdf = tmp_path / "hb6.pdf"
    pdf.write_bytes(b"%PDF-1.5 dummy")

    def mock_subp(cmd, *args, **kwargs):
        if cmd[0] == "lit" and "--no-ocr" in cmd:
            return MagicMock(returncode=0, stdout="--- Page 1 ---\n  背面\n")
        if cmd[0] == "lit":
            return MagicMock(returncode=0, stdout="Haisito HB6 Balance Charger OCR text")
        return MagicMock(returncode=1, stdout="")

    with patch("subprocess.run", side_effect=mock_subp):
        assert run_pdf_extraction(pdf) == "Haisito HB6 Balance Charger OCR text"


def test_extract_haisito_hb6_smart_charger():
    clean_sample = """
Haisito HB6 Balance Charger
Input Voltage Range: DC 11-18V
Charge Power Limited: Max. 80W
Charge Current Range: 0.1-6A
Discharge Power Limited: Max. 10W
Dimension: 133x87x33mm
Weight: 277g
"""
    ocr_sample = """
--- Page 1 ---
  Mult gual struction Manual
  BATT TYPE
  LiPo/Lilo/LiFe  CHK Time
  Key Boep/Buzzer
  CAUTION and NOTES
"""
    for sample in (clean_sample, ocr_sample):
        data = extract_appliance_data(sample)
        assert data["manufacturer"] == "Haisito"
        assert "Charger" in data["appliance_type"]
        assert data["name"] == "Haisito HB6 Smart Charger"
        assert data["model_number"] == "HB6"
        assert data["dimensions"] == "133 x 87 x 33 mm"
        assert data["weight"] == "277 g"
        assert "80W" in data["capacity"]
        assert "1-6S" in data["capacity"]
        assert any("JST-XH" in acc for acc in data["accessories"])
        assert any(err["code"] == "REVERSE POLARITY" for err in data["error_codes"])
        assert any(err["code"] == "CONTROL FAILURE" for err in data["error_codes"])


def test_create_homebox_entity_truncates_long_fields(tmp_path):
    from scripts.ingest_manual import create_homebox_entity

    dummy_pdf = tmp_path / "manual.pdf"
    dummy_pdf.write_bytes(b"%PDF-1.4 test")

    long_capacity = "Charge Power: Max. 80W; " + ("Spec detail " * 40)
    data = {
        "name": "Haisito HB6 Smart Charger",
        "appliance_type": "Smart Balance Charger",
        "manufacturer": "Haisito",
        "model_number": "HB6",
        "manual_number": "N/A (Multilingual Instruction Manual, 2023)",
        "dimensions": "133 x 87 x 33 mm",
        "capacity": long_capacity,
    }

    with patch("scripts.ingest_manual.hbctl_client.upsert_item", return_value={"id": "ent-1"}) as mock_upsert, \
         patch("scripts.ingest_manual.hbctl_client.get_item", return_value={}):
        entity_id = create_homebox_entity(data, dummy_pdf)

    assert entity_id == "ent-1"
    payload = mock_upsert.call_args.kwargs["from_json"]
    assert len(payload["description"]) <= 250
    assert payload["description"].endswith("...")
    assert len(payload["notes"]) <= 250
    assert payload["notes"].endswith("...")


def test_create_homebox_entity_classifies_manual_attachment(tmp_path):
    from scripts.ingest_manual import create_homebox_entity

    dummy_pdf = tmp_path / "manual.pdf"
    dummy_pdf.write_bytes(b"%PDF-1.4 test")
    data = {
        "name": "Test Appliance",
        "appliance_type": "Charger",
        "manufacturer": "TestCo",
        "model_number": "T-100",
    }

    # Case 1: uploaded manual has type="attachment" -> update to "manual"
    with patch("scripts.ingest_manual.hbctl_client.upsert_item", return_value={"id": "ent-1"}), \
         patch(
             "scripts.ingest_manual.hbctl_client.get_item",
             return_value={
                 "id": "ent-1",
                 "attachments": [
                     {"id": "att-1", "title": "manual.pdf", "type": "attachment"},
                     {"id": "att-2", "title": "photo.jpg", "type": "photo"},
                 ],
             },
         ), \
         patch("scripts.ingest_manual.hbctl_client.update_attachment") as mock_update:
        create_homebox_entity(data, dummy_pdf)
        mock_update.assert_called_once_with("ent-1", "att-1", attachment_type="manual")

    # Case 2: already classified as "manual" -> no update call
    with patch("scripts.ingest_manual.hbctl_client.upsert_item", return_value={"id": "ent-1"}), \
         patch(
             "scripts.ingest_manual.hbctl_client.get_item",
             return_value={
                 "id": "ent-1",
                 "attachments": [
                     {"id": "att-1", "title": "manual.pdf", "type": "manual"},
                 ],
             },
         ), \
         patch("scripts.ingest_manual.hbctl_client.update_attachment") as mock_update:
        create_homebox_entity(data, dummy_pdf)
        mock_update.assert_not_called()


def test_extract_oxo_cookie_press():
    sample = """
--- Page 1 ---
Cookie Press
Instructions & Recipes
--- Page 2 ---
Meet Your Cookie Press
Plunger knob
Non-slip lever
Contoured grip
Quick-release button
Clear body
Non-slip base
12 Stainless Steel Disks
Storage Case
--- Page 4 ---
Helpful Tips
Use cold or room temperature ungreased baking sheet.
Lever/top and plunger are hand wash only
12 Stainless Steel Disks Included
SNOWFLAKE WREATH FLEUR-DE-LIS HEART TREE BEAR
BUTTERCUP SUNFLOWER LEAF SHELL DAISY BUTTERFLY
Additional seasonal disk sets available at www.oxo.com
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "OXO"
    assert data["appliance_type"] == "Cookie Press"
    assert data["name"] == "OXO Good Grips Cookie Press"
    assert data["model_number"] == "Good Grips Cookie Press"
    assert "12 stainless steel" in data["capacity"].lower()
    assert any("Snowflake" in acc for acc in data["accessories"])
    assert any("hand wash only" in acc.lower() for acc in data["accessories"])
    assert any("ungreased" in err["action"].lower() for err in data["error_codes"])


def test_extract_mueller_multi_chopper_slicer():
    sample = """
--- Page 1 ---
    PRO-SERIES
    MULTI
    CHOPPER/
    SLICER
Instruction Manual
      MC-780
      MSS-780
--- Page 3 ---
The MUELLER Multi Chopper/Slicer blades are VERY SHARP.
--- Page 4 ---
Large Dicer 1/2" Small Dicer 1/4"
Safety Holder
--- Page 11 ---
Parts are TOP RACK dishwasher safe; keep the temperature below 65°C / 150°F.
--- Page 12 ---
support@muellerhome.us
www.muellerhome.us
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Mueller"
    assert data["appliance_type"] == "Multi Chopper/Slicer"
    assert data["name"] == "Mueller Pro-Series Multi Chopper/Slicer"
    assert data["model_number"] == "MC-780 / MSS-780"
    assert "8 interchangeable" in data["capacity"].lower()
    assert any("Large Dicer" in acc for acc in data["accessories"])
    assert any("Safety Holder" in acc for acc in data["accessories"])
    assert any("150°F" in err["action"] for err in data["error_codes"])


def test_extract_infinity_x1_under_cabinet_lights():
    sample = """
--- Page 1 ---
ITM. / ART. 1938108
©2021 INFINITY XI LLC
UNDER-CABINET LIGHTS
FL1 STANDARD
HIGH 200 LUMENS 10 h 10 m 30cd
Web: myproduct.infinityx1.com
Email: support@infinityx1.com
--- Page 2 ---
Charging: 6 hrs to fully charge (USB-C)
--- Page 9 ---
LIGHT - ICR 4025180 battery 2200 mAh 3.7V
REMOTE CONTROL - ICR 4025180 battery 200 mAh 3.7V
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Infinity X1"
    assert data["appliance_type"] == "Under-Cabinet Lights"
    assert data["name"] == "Infinity X1 Under-Cabinet Lights"
    assert data["model_number"] == "1938108"
    assert "200 lumens" in data["capacity"].lower()
    assert "2200 mah" in data["capacity"].lower()
    assert any("Remote Control" in acc for acc in data["accessories"])
    assert any("3M Stickers" in acc for acc in data["accessories"])
    assert any("15 seconds" in err["action"] for err in data["error_codes"])


def test_extract_m5stack_cardputer_adv():
    schematic_sample = """
--- Page 1 ---
COU1 TP4057 SY7088 SY8089
--- Page 2 ---
STAMP-S3-DIP-1.27
TCA8418RTWR
--- Page 3 ---
BMI270 NS4150B ES8311
"""
    docs_sample = """
M5Stack Cardputer-Adv
SKU:K132-Adv
Programmable card-sized computer powered by the Stamp-S3A core module (ESP32-S3FN8).
"""
    for sample in (schematic_sample, docs_sample):
        data = extract_appliance_data(sample)
        assert data["manufacturer"] == "M5Stack"
        assert data["appliance_type"] == "Programmable Card Computer"
        assert data["name"] == "M5Stack Cardputer-Adv"
        assert data["model_number"] == "K132-Adv"
        assert "esp32-s3fn8" in data["capacity"].lower()
        assert "1500 mah" in data["capacity"].lower()
        assert "84.0 x 54.0 x 19.6 mm" in data["dimensions"]
        assert "81.0 g" in data["weight"]
        assert any("Stamp-S3A" in acc for acc in data["accessories"])
        assert any("TCA8418RTWR" in acc for acc in data["accessories"])
        assert any("https://docs.m5stack.com/en/core/Cardputer-Adv" in acc for acc in data["accessories"])
        assert any("Download Mode" in err["code"] and "G0" in err["action"] for err in data["error_codes"])
        assert any("RGB LED" in err["code"] and "GPIO38" in err["action"] for err in data["error_codes"])
        assert any("Charging" in err["code"] and "ON" in err["action"] for err in data["error_codes"])


def test_extract_klein_tools_ncvt3p():
    sample = """
--- Page 1 ---
INSTRUCTIONS - dual-range Non-Contact Voltage Tester with Flashlight NCVT-3P
IP67  CAT IV 1000V
--- Page 2 ---
""" + (" " * 5200) + """
KLEIN TOOLS, INC.
The Klein Tools NCVT-3P is a dual-range non-contact voltage tester (NCVT) with flashlight.
Mode 1: 70 to 1000V AC
Mode 2: 12 to 1000V AC
Dimensions: 6.0" x 0.96" x 1.16" (152 x 24 x 29 mm)
Weight: 2.5 oz. (72 g) including batteries
www.kleintools.com
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Klein Tools"
    assert data["appliance_type"] == "Non-Contact Voltage Tester"
    assert data["name"] == "Klein Tools NCVT-3P Non-Contact Voltage Tester"
    assert data["model_number"] == "NCVT-3P"
    assert "70" in data["capacity"].lower()
    assert "12" in data["capacity"].lower()
    assert "cat iv 1000v" in data["capacity"].lower()
    assert "ip67" in data["capacity"].lower()
    assert "152 x 24 x 29 mm" in data["dimensions"]
    assert "72 g" in data["weight"]
    assert any("AAA" in acc for acc in data["accessories"])
    assert any("O-ring" in acc for acc in data["accessories"])
    assert any("www.kleintools.com" in acc for acc in data["accessories"])
    assert any("Blinking Red" in err["code"] and "flashlight" in err["meaning"].lower() for err in data["error_codes"])
    assert any("Silent Operation" in err["code"] for err in data["error_codes"])
    assert any("Red Tip LED" in err["code"] for err in data["error_codes"])


def test_extract_roborock_q7_l5():
    sample = """
--- Page 1 ---
Roborock Q7 Series
Robotic Vacuum Cleaner User Manual
--- Page 4 ---
only use with roborock AED08HRR or SPCDZ03RR (use with roborock BLJ18WD200080P-V)
14.4 V/3200 mAh (TYP) lithium-ion battery.
--- Page 10 ---
Model: RRA0TAC
Battery: 14.4V/3200mAh (TYP)
Charging Dock Model: SPCDZ03RR
Power Supply Model: BLJ18WD200080P-V
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Roborock"
    assert data["appliance_type"] == "Robotic Vacuum Cleaner"
    assert data["name"] == "Roborock Q7 L5"
    assert data["model_number"] == "Q7 L5 / RRA0TAC"
    assert "3200mah" in data["capacity"].lower()
    assert "2.4 ghz" in data["capacity"].lower()
    assert "spcdz03rr" in data["capacity"].lower()
    assert any("Washable Filter" in acc for acc in data["accessories"])
    assert any("Mop Cloth" in acc for acc in data["accessories"])
    assert any("SPCDZ03RR" in acc for acc in data["accessories"])
    assert not any("Disposable Auto-Empty Dust Bag" in acc for acc in data["accessories"])
    assert any("Flashing Red" in err["code"] for err in data["error_codes"])
    assert any("Reset WiFi" in err["code"] and "3 seconds" in err["action"] for err in data["error_codes"])
    assert any("Factory Reset" in err["code"] and "Dock" in err["action"] and "5 seconds" in err["action"] for err in data["error_codes"])


def test_extract_learning_resources_botley():
    sample = """
--- Page 1 ---
Botley the Robot
--- Page 2 ---
Botley is a screen-free coding toy for children aged 5+
There are two programming modes: Line Following and Coding
--- Page 3 ---
Using the Remote Programmer
--- Page 4 ---
Turning Botley ON: slide the switch to either CODE or LINE FOLLOWING modes.
--- Page 6 ---
Botley can perform sequences of up to 80 steps!
--- Page 9 ---
Hand-drawn lines must be between 4mm and 10mm wide and solid black against white.
"""
    data = extract_appliance_data(sample)
    assert data["manufacturer"] == "Learning Resources"
    assert data["appliance_type"] == "Coding Robot"
    assert data["name"] == "Learning Resources Botley the Coding Robot"
    assert data["model_number"] == "Botley"
    assert "80-step" in data["capacity"].lower()
    assert "line following" in data["capacity"].lower()
    assert any("Remote Programmer" in acc for acc in data["accessories"])
    assert any("Coding Cards" in acc for acc in data["accessories"])
    assert any("Puzzle Tiles" in acc for acc in data["accessories"])
    assert any("TRANSMIT" in err["code"] for err in data["error_codes"])
    assert any("80-Step" in err["code"] for err in data["error_codes"])
    assert any("LINE Mode" in err["code"] for err in data["error_codes"])





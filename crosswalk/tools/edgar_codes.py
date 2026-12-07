"""Extract the distinct IPCC 2006 codes (with names, substance, fossil_bio) present in
EDGAR 2026 GHG xlsx files ("IPCC 2006" sheet, header row 10). Usage:
  python -I edgar_codes.py OUT.csv file1.xlsx [file2.xlsx ...]"""
import sys, csv, os
import openpyxl
out = sys.argv[1]
rows = {}
for path in sys.argv[2:]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    print(os.path.basename(path), wb.sheetnames, file=sys.stderr)
    ws = wb["IPCC 2006"]
    hdr = None
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if hdr is None:
            if r and "ipcc_code_2006_for_standard_report" in r:
                hdr = list(r); print(" header row", i + 1, hdr[:9], file=sys.stderr)
                ix = {k: hdr.index(k) for k in ("ipcc_code_2006_for_standard_report",
                      "ipcc_code_2006_for_standard_report_name", "Substance", "fossil_bio")}
            continue
        code = r[ix["ipcc_code_2006_for_standard_report"]]
        if code is None: continue
        key = (os.path.basename(path), code, r[ix["ipcc_code_2006_for_standard_report_name"]],
               r[ix["Substance"]], r[ix["fossil_bio"]])
        rows[key] = rows.get(key, 0) + 1
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["edgar_file", "ipcc2006_code", "name", "substance", "fossil_bio", "n_country_rows"])
    for k in sorted(rows): w.writerow(list(k) + [rows[k]])

# M17.1 Provenance and Reproducibility Audit

## Builder review

The M17 builder records API metadata, file URL, public license name/URL, expected byte count and repository-provided MD5, then writes SHA-256 into the manifest. The selected Zenodo record states CC BY 4.0; the two Figshare items state CC BY-NC 4.0. API JSON is retained. No restricted paper PDF or unlicensed publisher copy is fetched.

The audit found that the original `fetch()` wrote to the destination before checking the size and MD5 and replaced any existing file on every run. This made a corrupted or changed download capable of replacing a preserved original before an exception. M17.1 revises the builder: it now validates bytes before first write, reuses an existing file only when its expected size and MD5 pass, refuses to overwrite a mismatching existing file, and refuses a download when explicit license metadata is missing. It stores a SHA-256 for each verified file.

## Tests and expected variability

`tests/test_m17_integrity.py` contains offline `unittest` cases for valid bytes, changed bytes, first write, matching existing-file preservation and refusal to overwrite a corrupt existing file. Run with:

```powershell
py -3.14 -m unittest discover -s tests -p "test_m17*.py" -v
```

The downloaded-file JSON includes a verification timestamp, and upstream API metadata may change fields such as reported file order or descriptive text. Those fields are expected non-byte-deterministic. CSV measurement rows should be stable for a fixed source-code revision; they are manually transcribed, and network retrieval refreshes only API metadata and licensed source bytes. The raw-file SHA-256 values are stable if the source file bytes are unchanged.

The checksum manifest stores file paths relative to `research_data/m17/`. Verify from that directory:

```bash
cd research_data/m17 && sha256sum -c manifests/checksums.sha256
```

Running from the repository root with `sha256sum -c research_data/m17/manifests/checksums.sha256` is incorrect because the listed paths are relative to the M17 data directory.

## Limits and integrity result

The builder is not a scientific extraction test: it does not independently validate each CSV claim against article text, and it does not prove same-coupon linkage. The M17.1 paper/workbook reconciliation therefore remains a separate documented audit. XLS formula values should not be silently treated as observations. The old raw files were checked against their stored hashes before inspection and remained unchanged afterward.

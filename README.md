# Media Asset Auditor

A Python CLI for reviewing a video or animation project folder. It inventories media and supporting files, reports file sizes and SHA-256 checksums, and flags byte-identical duplicates. It never moves or deletes source assets.

## Run

```bash
python audit.py ./example-assets --output manifest.csv
python -m unittest -v
```

Python 3.10+ only. The included sample files are short demo text, not actual media.

## Use cases
- Check for duplicate downloads or asset versions by hash.
- Generate a handoff inventory for editors.
- Verify identical file contents across copies.

The scan covers regular files recursively and skips symbolic links, hidden paths, and the output report. For large files, hashing uses bounded chunks. Identical hashes flag exact duplicate bytes, not visually similar content.

This is an AI-assisted portfolio starter. Review and adapt it before using it on production files.

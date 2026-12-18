# Cloud Storage File Manager

A small Python script for AWS S3 file operations:

- Upload files
- Download files
- List files in a bucket (optionally filtered by key prefix)
- Delete files
- Show tags for a file

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Configure AWS credentials using any supported method:

- `aws configure`
- Environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`

## Usage

Upload a file with optional metadata and tags:

```bash
python cloud_file_manager.py --bucket my-bucket upload --source ./example.txt --target docs/example.txt --metadata author=harsh project=TechNova --tags env=dev type=text
```

Download a file:

```bash
python cloud_file_manager.py --bucket my-bucket download --target docs/example.txt --destination ./downloaded-example.txt
```

List all files:

```bash
python cloud_file_manager.py --bucket my-bucket list
```

List only objects whose keys start with a prefix:

```bash
python cloud_file_manager.py --bucket my-bucket list --prefix docs/
```

Delete a file:

```bash
python cloud_file_manager.py --bucket my-bucket delete --target docs/example.txt
```

Show tags on a file:

```bash
python cloud_file_manager.py --bucket my-bucket tags --target docs/example.txt
```

## Permissions

Use an IAM identity with only the S3 permissions required for the operations you need. Avoid hard-coding AWS credentials or placing them in the repository.

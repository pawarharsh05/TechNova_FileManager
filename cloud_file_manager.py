import argparse
import os
import sys
from urllib.parse import urlencode

import boto3
from botocore.exceptions import ClientError


def s3_client(region_name=None):
    session = boto3.session.Session()
    return session.client('s3', region_name=region_name)


def build_tag_string(tags):
    if not tags:
        return ''
    kv_pairs = []
    for tag in tags:
        if '=' not in tag:
            raise ValueError(f"Invalid tag format: '{tag}'. Use key=value.")
        key, value = tag.split('=', 1)
        kv_pairs.append((key, value))
    return urlencode(kv_pairs)


def upload_file(bucket_name, file_path, object_name=None, metadata=None, tags=None, region=None):
    if object_name is None:
        object_name = os.path.basename(file_path)

    client = s3_client(region)
    extra_args = {}
    if metadata:
        extra_args['Metadata'] = metadata
    if tags:
        extra_args['Tagging'] = build_tag_string(tags)

    try:
        client.upload_file(file_path, bucket_name, object_name, ExtraArgs=extra_args)
        print(f"Uploaded '{file_path}' to s3://{bucket_name}/{object_name}")
    except ClientError as error:
        print(f"S3 upload failed: {error}")
        sys.exit(1)


def download_file(bucket_name, object_name, dest_path, region=None):
    client = s3_client(region)
    try:
        client.download_file(bucket_name, object_name, dest_path)
        print(f"Downloaded s3://{bucket_name}/{object_name} to '{dest_path}'")
    except ClientError as error:
        print(f"S3 download failed: {error}")
        sys.exit(1)


def list_files(bucket_name, prefix=None, region=None):
    client = s3_client(region)
    paginator = client.get_paginator('list_objects_v2')
    page_iterator = paginator.paginate(Bucket=bucket_name, Prefix=prefix or '')
    found = False
    for page in page_iterator:
        for obj in page.get('Contents', []):
            found = True
            print(obj['Key'])
    if not found:
        print('No objects found.')


def delete_file(bucket_name, object_name, region=None):
    client = s3_client(region)
    try:
        client.delete_object(Bucket=bucket_name, Key=object_name)
        print(f"Deleted s3://{bucket_name}/{object_name}")
    except ClientError as error:
        print(f"S3 delete failed: {error}")
        sys.exit(1)


def get_tags(bucket_name, object_name, region=None):
    client = s3_client(region)
    try:
        response = client.get_object_tagging(Bucket=bucket_name, Key=object_name)
        tags = response.get('TagSet', [])
        if not tags:
            print('No tags found.')
            return
        for tag in tags:
            print(f"{tag['Key']}={tag['Value']}")
    except ClientError as error:
        print(f"Retrieve tags failed: {error}")
        sys.exit(1)


def parse_metadata(metadata_args):
    metadata = {}
    for md in metadata_args:
        if '=' not in md:
            raise ValueError(f"Invalid metadata format: '{md}'. Use key=value.")
        key, value = md.split('=', 1)
        metadata[key] = value
    return metadata


def main():
    parser = argparse.ArgumentParser(description='S3 Cloud Storage File Manager')
    parser.add_argument('--bucket', required=True, help='S3 bucket name')
    parser.add_argument('--region', help='AWS region name (optional)')
    subparsers = parser.add_subparsers(dest='command', required=True)

    upload_parser = subparsers.add_parser('upload', help='Upload a file to S3')
    upload_parser.add_argument('--source', required=True, help='Local file path to upload')
    upload_parser.add_argument('--target', help='S3 object key to use')
    upload_parser.add_argument('--metadata', nargs='*', default=[], help='Metadata tags to attach, key=value')
    upload_parser.add_argument('--tags', nargs='*', default=[], help='S3 object tags to attach, key=value')

    download_parser = subparsers.add_parser('download', help='Download a file from S3')
    download_parser.add_argument('--target', required=True, help='S3 object key to download')
    download_parser.add_argument('--destination', required=True, help='Local destination path')

    list_parser = subparsers.add_parser('list', help='List objects in the S3 bucket')
    list_parser.add_argument('--prefix', help='Only list object keys that start with this S3 prefix')

    delete_parser = subparsers.add_parser('delete', help='Delete an object from S3')
    delete_parser.add_argument('--target', required=True, help='S3 object key to delete')

    tag_parser = subparsers.add_parser('tags', help='Show tags for an object')
    tag_parser.add_argument('--target', required=True, help='S3 object key to inspect')

    args = parser.parse_args()

    try:
        if args.command == 'upload':
            metadata = parse_metadata(args.metadata) if args.metadata else None
            tags = args.tags if args.tags else None
            upload_file(args.bucket, args.source, object_name=args.target, metadata=metadata, tags=tags, region=args.region)
        elif args.command == 'download':
            download_file(args.bucket, args.target, args.destination, region=args.region)
        elif args.command == 'list':
            list_files(args.bucket, prefix=args.prefix, region=args.region)
        elif args.command == 'delete':
            delete_file(args.bucket, args.target, region=args.region)
        elif args.command == 'tags':
            get_tags(args.bucket, args.target, region=args.region)
    except ValueError as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == '__main__':
    main()

import json
import boto3
import urllib.parse
from PIL import Image
import os

s3_client = boto3.client("s3")


def lambda_handler(event, context):
    print("Event:", json.dumps(event))

    for record in event["Records"]:
        body = record.get("body")
        if not body:
            continue

        try:
            sns_message = json.loads(body)
        except:
            continue

        message = sns_message.get("Message")
        if not message:
            continue

        try:
            s3_event = json.loads(message)
        except:
            continue

        for s3_record in s3_event.get("Records", []):
            s3_info = s3_record.get("s3")
            if not s3_info:
                continue

            bucket = s3_info["bucket"]["name"]
            key = urllib.parse.unquote_plus(
                s3_info["object"]["key"], encoding="utf-8"
            )

            filename = os.path.basename(key)
            download_path = f"/tmp/{filename}"
            resized_name = f"resized-{filename}"
            upload_path = f"/tmp/{resized_name}"

            s3_client.download_file(bucket, key, download_path)

            image = Image.open(download_path)
            image.thumbnail((128, 128))
            image.save(upload_path)

            dest_bucket = f"{bucket}-resized"
            s3_client.upload_file(upload_path, dest_bucket, resized_name)

    return {"statusCode": 200}

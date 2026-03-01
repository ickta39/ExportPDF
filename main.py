import argparse
import io
from os import makedirs
import os.path
import re
import traceback

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.http import MediaIoBaseDownload
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/drive"]

MIME_FOLDER = "application/vnd.google-apps.folder"
MIME_DOCUMENT = "application/vnd.google-apps.document"

EXPORT_TYPES = {
    "pdf": {
        "extension": "pdf",
        "mime": "application/pdf"
    },
    "markdown": {
        "extension": "md",
        "mime": "text/markdown"
    }
}

parser = argparse.ArgumentParser(description="ExportPDF")

parser.add_argument("folder")
parser.add_argument("--type", choices=EXPORT_TYPES.keys(), default="markdown")

args = parser.parse_args()

def sanitize_filename(filename):
    # Windowsで使えない記号: \ / : * ? " < > |
    # これらを正規表現で指定して空文字に書き換えます
    prohibited_chars = r'[\\/:*?"<>|]'

    # 記号を削除
    clean_name = re.sub(prohibited_chars, '', filename)

    return clean_name

def export(service, output, item, export_type: dict[str, str]):
    fn = f"{output}{sanitize_filename(item['name'])}.{export_type['extension']}"
    if os.path.exists(fn):
        print(f"Duplicate! Ignoring: {fn}")
        return


    request = service.files().export_media(fileId=item["id"], mimeType=export_type["mime"])
    file = io.BytesIO()
    downloader = MediaIoBaseDownload(file, request)

    done = False
    while done is False:
        status, done = downloader.next_chunk()

        print(f"Downloading... ({item['name']}): {int(status.progress() * 100)}%")

    with open(fn, "wb") as f:
        print(f"Writing: {fn}")
        f.write(file.getvalue())

def loopupFolder(service, folder_id: str, nest):
    makedirs(nest, exist_ok=True)
    print(nest)
    try:
        results = (
            service.files()
                .list(
                    pageSize=50,
                    q=f"'{folder_id}' in parents and (mimeType = 'application/vnd.google-apps.folder' or mimeType='application/vnd.google-apps.document')",
                    fields="nextPageToken, files(id, name, mimeType)"
                )
                .execute()
        )
        items = results.get("files", [])

        for item in items:
            if MIME_FOLDER == item["mimeType"]:
                loopupFolder(service, item["id"], nest + item["name"] + "/")
                continue

            export(service, nest, item, EXPORT_TYPES[args.type])
    except Exception as e:
        print(traceback.print_exception(e))


def main():
    """Shows basic usage of the Drive v3 API.
    Prints the names and ids of the first 10 files the user has access to.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "creds.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
            # Save the credentials for the next run
            with open("token.json", "w") as token:
                token.write(creds.to_json())

    try:
        service = build("drive", "v3", credentials=creds)

        loopupFolder(service, args.folder, "output/")
    except HttpError as error:
        # TODO(developer) - Handle errors from drive API.
        print(f"An error occurred: {error}")


if __name__ == "__main__":
  main()

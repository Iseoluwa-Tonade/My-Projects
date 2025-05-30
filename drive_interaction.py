# Google Drive API Interaction Script
#
# This script demonstrates how to authenticate with the Google Drive API
# and perform basic operations like listing files and downloading file content.
#
# Pre-requisites:
# 1. Enable the Google Drive API in your Google Cloud Console project.
# 2. Create OAuth 2.0 credentials (for a "Desktop app") and download
#    the `credentials.json` file. Place this file in the same
#    directory as this script.
#
# Installation of required libraries:
# You can install the necessary libraries using pip:
#
# pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
#

import os
import io
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseDownload

# Define the scopes for the API request.
# `drive.readonly` provides read-only access to files.
# For more permissive access, you might use `https://www.googleapis.com/auth/drive`
# or other scopes available in the Google Drive API documentation.
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'

def authenticate_google_drive():
    """
    Handles OAuth 2.0 authentication for the Google Drive API.
    Loads existing credentials from `token.json` if available,
    otherwise initiates the OAuth 2.0 flow using `credentials.json`.
    Saves new/refreshed credentials to `token.json`.

    Returns:
        google.oauth2.credentials.Credentials: The authenticated credentials object,
                                               or None if authentication fails.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists(TOKEN_FILE):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        except Exception as e:
            print(f"Error loading token.json: {e}. Will attempt to re-authenticate.")
            creds = None

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                print("Credentials expired. Refreshing token...")
                creds.refresh(Request())
            except Exception as e:
                print(f"Error refreshing token: {e}")
                creds = None # Force re-authentication
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"Error: '{CREDENTIALS_FILE}' not found.")
                print("Please download it from Google Cloud Console and place it in this directory.")
                return None
            try:
                print(f"'{TOKEN_FILE}' not found or invalid. Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE, SCOPES)
                # port=0 makes it find a random available port
                creds = flow.run_local_server(port=0)
            except Exception as e:
                print(f"Error during authentication flow: {e}")
                return None
        # Save the credentials for the next run
        if creds:
            try:
                with open(TOKEN_FILE, 'w') as token:
                    token.write(creds.to_json())
                print(f"Credentials saved to '{TOKEN_FILE}'")
            except Exception as e:
                print(f"Error saving token to '{TOKEN_FILE}': {e}")
    
    if creds and creds.valid:
        print("Authentication successful.")
    else:
        print("Authentication failed.")
        return None
        
    return creds

def list_drive_files(creds, count=10):
    """
    Lists files from the user's Google Drive.

    Args:
        creds: Authenticated Google credentials.
        count (int): Maximum number of files to list.
    """
    if not creds:
        print("Cannot list files: Authentication credentials are not available.")
        return

    try:
        service = build('drive', 'v3', credentials=creds)

        print(f"\nListing up to {count} files from Google Drive:")
        # Call the Drive v3 API
        results = service.files().list(
            pageSize=count,
            fields="nextPageToken, files(id, name, mimeType)"
        ).execute()
        items = results.get('files', [])

        if not items:
            print('No files found.')
        else:
            print('Files:')
            for item in items:
                print(f"- Name: {item['name']} (ID: {item['id']}, Type: {item['mimeType']})")
    except HttpError as error:
        print(f'An API error occurred: {error}')
    except Exception as e:
        print(f"An unexpected error occurred while listing files: {e}")

def get_file_content(creds, file_id):
    """
    Downloads and reads the content of a specific file from Google Drive.
    Supports Google Docs (exported as text/plain) and plain text files.

    Args:
        creds: Authenticated Google credentials.
        file_id (str): The ID of the file to download.

    Returns:
        str: The content of the file as a string, or None if an error occurs
             or the file type is not supported.
    """
    if not creds:
        print("Cannot get file content: Authentication credentials are not available.")
        return None

    try:
        service = build('drive', 'v3', credentials=creds)

        # First, get file metadata to check its MIME type
        file_metadata = service.files().get(fileId=file_id, fields='mimeType, name').execute()
        mime_type = file_metadata.get('mimeType')
        file_name = file_metadata.get('name')
        print(f"\nAttempting to download content for: '{file_name}' (ID: {file_id}, Type: {mime_type})")

        request = None
        if mime_type == 'application/vnd.google-apps.document':
            print("This is a Google Doc. Exporting as text/plain...")
            request = service.files().export_media(fileId=file_id, mimeType='text/plain')
        elif mime_type == 'text/plain':
            print("This is a plain text file. Downloading directly...")
            request = service.files().get_media(fileId=file_id)
        else:
            print(f"File type '{mime_type}' is not currently supported for direct content extraction by this script.")
            print("You can download it manually or extend this script to support more types.")
            return None

        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"Download progress: {int(status.progress() * 100)}%.")

        fh.seek(0)
        content = fh.read().decode('utf-8')
        print("File content downloaded successfully.")
        return content

    except HttpError as error:
        print(f'An API error occurred while getting file content: {error}')
        if error.resp.status == 404:
            print(f"Error: File with ID '{file_id}' not found.")
        elif error.resp.status == 403:
            print(f"Error: Insufficient permissions to access file '{file_id}'. Ensure the scope used grants access.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while getting file content: {e}")
        return None

if __name__ == '__main__':
    print("Google Drive API Interaction Script")
    print("-----------------------------------")
    print(f"This script requires '{CREDENTIALS_FILE}' from Google Cloud Console to be in the same directory.")
    print(f"It will create/use '{TOKEN_FILE}' to store OAuth tokens.\n")

    creds = authenticate_google_drive()

    if creds:
        list_drive_files(creds, count=5) # List the first 5 files

        # --- Example of how to get file content ---
        # To use this, replace 'your_file_id_here' with an actual file ID
        # from your Google Drive (e.g., one listed by list_drive_files).
        #
        # Make sure the file is either a Google Doc or a plain text file.
        #
        # example_file_id = 'your_file_id_here'
        # if example_file_id != 'your_file_id_here': # Simple check to ensure it's changed
        #     print(f"\n--- Example: Getting content for file ID: {example_file_id} ---")
        #     content = get_file_content(creds, example_file_id)
        #     if content:
        #         print("\n--- File Content (first 500 chars) ---")
        #         print(content[:500])
        #         print("--------------------------------------")
        # else:
        #     print("\nTo test get_file_content():")
        #     print(f"1. Uncomment the example lines in the script.")
        #     print(f"2. Replace 'your_file_id_here' with a valid file ID (Google Doc or plain text).")
        pass # Placeholder for the commented out section to avoid linting issues if it's the last line
    else:
        print("\nCould not authenticate with Google Drive. Exiting.")

import boto3
import uuid
import json
from decimal import Decimal
from botocore.exceptions import ClientError, NoCredentialsError

# Hardcoded table/bucket names for the prototype
S3_BUCKET_NAME = "sejal-dhanve"
DYNAMODB_TABLE_NAME = "CandidateProfiles"

class AWSServices:
    def __init__(self):
        try:
            # We don't automatically crash if they don't have AWS creds local yet, 
            # we'll mock the responses gracefully instead!
            boto3.client('sts').get_caller_identity()
            self.s3 = boto3.client('s3', region_name='eu-north-1')
            self.dynamodb = boto3.resource('dynamodb', region_name='eu-north-1')
            self.polly = boto3.client('polly', region_name='eu-north-1')
            self.ses = boto3.client('ses', region_name='eu-north-1')
            self.credentials_valid = True
            print("[AWS] Valid credentials found. Cloud services LIVE.")
        except (ClientError, NoCredentialsError):
            print("[AWS MOCK] No AWS Credentials found. Operating in local-only mock UI mode.")
            self.credentials_valid = False

    def upload_resume_s3(self, file_bytes: bytes, filename: str) -> str:
        """Uploads a resume to S3 and returns the Object Key."""
        object_key = f"resumes/{uuid.uuid4()}_{filename}"
        
        if not self.credentials_valid:
            print(f"[AWS MOCK] Bypassing S3 Upload for {filename}")
            return object_key
            
        try:
            self.s3.put_object(
                Bucket=S3_BUCKET_NAME,
                Key=object_key,
                Body=file_bytes
            )
            return object_key
        except Exception as e:
            print(f"S3 Error: {e}")
            return object_key

    def put_candidate_profile(self, profile_data: dict, s3_key: str) -> bool:
        """Saves parsed candidate base features into DynamoDB."""
        if not self.credentials_valid:
            print("[AWS MOCK] Bypassing DynamoDB Put")
            return True
            
        try:
            table = self.dynamodb.Table(DYNAMODB_TABLE_NAME)
            
            # Serialize floats to Decimals for DynamoDB
            item = json.loads(json.dumps({
                "profile_id": str(uuid.uuid4()),
                "s3_key": s3_key,
                "education": profile_data.get("education", ""),
                "experience_level": profile_data.get("experience", ""),
                "raw_years_found": profile_data.get("raw_years_found", 0),
                "suggested_role": profile_data.get("suggested_job_title", "")
            }), parse_float=Decimal)
            
            table.put_item(Item=item)
            return True
        except Exception as e:
            print(f"DynamoDB Error: {e}")
            return False

    def synthesize_speech(self, text: str) -> bytes:
        """Calls Amazon Polly to generate an MP3 audio stream of the text."""
        if not self.credentials_valid:
            print("[AWS MOCK] Bypassing Polly TTS")
            # Return an empty MP3 header just so frontend doesn't crash
            return b""
            
        try:
            # Polly Neural engines limit text size per request
            chunk = text[:2900]
            
            response = self.polly.synthesize_speech(
                Text=chunk,
                OutputFormat='mp3',
                VoiceId='Matthew', 
                Engine='neural'
            )
            
            if 'AudioStream' in response:
                return response['AudioStream'].read()
            return b""
        except Exception as e:
            print(f"Polly Error: {e}")
            return b""

    def get_history(self) -> list:
        """Fetches all past Candidate Profiles logged dynamically in DynamoDB."""
        if not self.credentials_valid:
            print("[AWS MOCK] Bypassing DynamoDB Scan")
            return []
            
        try:
            table = self.dynamodb.Table(DYNAMODB_TABLE_NAME)
            response = table.scan()
            return response.get('Items', [])
        except Exception as e:
            print(f"DynamoDB Scan Error: {e}")
            return []

    def get_presigned_url(self, s3_key: str) -> str:
        """Generates a temporary downloadable link natively bridging strict IAM boundaries."""
        if not self.credentials_valid:
            return "#"
            
        try:
            url = self.s3.generate_presigned_url(
                ClientMethod='get_object',
                Params={
                    'Bucket': S3_BUCKET_NAME,
                    'Key': s3_key
                },
                ExpiresIn=3600
            )
            return url
        except Exception as e:
            print(f"S3 Presigned URL Error: {e}")
            return "#"

    def send_email_ses(self, recipient: str, letter_text: str) -> bool:
        """Dispatches Cover Letter through Amazon Simple Email Service natively."""
        if not self.credentials_valid:
            print(f"[AWS MOCK] Bypassing SES Email to {recipient}")
            return True
            
        try:
            self.ses.send_email(
                # Utilizing standard isolated Sandbox boundaries, Source must theoretically be verified. 
                # For this localized iteration, we set sender = recipient mimicking a forward proxy.
                Source=recipient, 
                Destination={
                    'ToAddresses': [recipient]
                },
                Message={
                    'Subject': {
                        'Data': '✨ Your Intelligent AI Cover Letter (PGM-Generated)',
                        'Charset': 'UTF-8'
                    },
                    'Body': {
                        'Text': {
                            'Data': letter_text,
                            'Charset': 'UTF-8'
                        }
                    }
                }
            )
            return True
        except Exception as e:
            raise Exception(f"AWS SES Transmission Blocked: {str(e)}")

aws_service = AWSServices()

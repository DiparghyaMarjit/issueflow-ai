# AWS S3 Setup for Attachments

Task attachments are stored in S3 (or S3-compatible storage).

## Create bucket

1. AWS Console → **S3** → **Create bucket**.
2. Name: e.g. `issueflow-attachments-prod`.
3. Block public access (use presigned URLs for downloads).
4. Enable versioning (optional, recommended).

## IAM policy

Create an IAM user with programmatic access and attach:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:PutObject", "s3:GetObject", "s3:DeleteObject"],
      "Resource": "arn:aws:s3:::issueflow-attachments-prod/*"
    }
  ]
}
```

## CORS (for direct browser uploads)

```json
[
  {
    "AllowedHeaders": ["*"],
    "AllowedMethods": ["GET", "PUT", "POST"],
    "AllowedOrigins": ["https://your-app.vercel.app"],
    "ExposeHeaders": ["ETag"]
  }
]
```

## Backend environment

```env
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1
S3_BUCKET_NAME=issueflow-attachments-prod
S3_ENDPOINT_URL=
```

Leave `S3_ENDPOINT_URL` empty for AWS. For MinIO or LocalStack in dev:

```env
S3_ENDPOINT_URL=http://localhost:9000
```

## Local development with MinIO

Add to `docker-compose.yml`:

```yaml
minio:
  image: minio/minio
  command: server /data --console-address ":9001"
  ports:
    - "9000:9000"
    - "9001:9001"
  environment:
    MINIO_ROOT_USER: minioadmin
    MINIO_ROOT_PASSWORD: minioadmin
```

## Presigned URL flow

1. Client requests upload URL from `POST /api/v1/attachments/presign`.
2. Client uploads directly to S3.
3. Client confirms upload via `POST /api/v1/attachments`.

(Implement presign endpoints in `AttachmentService` when enabling production uploads.)

## Cost optimization

- Set lifecycle rules to transition old attachments to Glacier.
- Use CloudFront CDN for frequently accessed files.

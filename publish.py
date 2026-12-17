"""Snapshot to a private S3 prefix. Run export.py --spark before publishing."""
import boto3,os,datetime
from pipeline import DATA
client=boto3.client('s3')
bucket=os.environ['SC_BUCKET']
prefix='supply360/'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'/'
for folder in ['bi','silver','gold']:
    root=DATA/folder
    if not root.is_dir() or (folder!='bi' and not (root/'_SUCCESS').exists()):raise SystemExit('Missing complete snapshot '+folder)
    for file in root.rglob('*'):
        if file.is_file() and file.suffix in ('.csv','.parquet'):
            client.upload_file(str(file),bucket,prefix+file.relative_to(DATA).as_posix(),ExtraArgs={'ServerSideEncryption':'AES256'})
client.put_object(Bucket=bucket,Key=prefix+'_SUCCESS',Body=b'',ServerSideEncryption='AES256')
print(prefix)

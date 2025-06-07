import mimetypes

import boto3
import filetype
from botocore.exceptions import ClientError

import config
# from logger import logger

s3_client = boto3.client('s3',
                         region_name=config.region_name,
                         aws_access_key_id=config.aws_access_key_id,
                         aws_secret_access_key=config.aws_secret_access_key)


def upload_files(path_local, path_s3):
    """
    上传（重复上传会覆盖同名文件）
    :param path_local: 本地路径
    :param path_s3: s3路径
    """
    # logger.info('Start upload files.')

    if not upload_single_file(path_local, path_s3):
        # logger.error('Upload files failed.')
        pass

    # logger.info('Upload files successful.')


def upload_single_file(src_local_path, dest_s3_path):
    """
    上传单个文件
    :param src_local_path:
    :param dest_s3_path:
    :return:
    """
    try:
        with open(src_local_path, 'rb') as f:
            s3_client.upload_fileobj(f, config.bucket_name, dest_s3_path, ExtraArgs={'ACL': 'public-read', 'ContentType': get_type(src_local_path)})
    except Exception as e:
        # logger.error('Upload data failed. | src: %s | dest: %s | Exception: %s' % (src_local_path, dest_s3_path, e))
        return False

    return True


def generate_tmp_url(object_key, expiration=86400):
    try:
        tmp_url = s3_client.generate_presigned_url('get_object', Params={'Bucket': config.bucket_name, 'Key': object_key}, ExpiresIn=expiration)
        return tmp_url
    except ClientError as e:
        # logger.error(e)
        pass


def get_type(file_path):
    kind = filetype.guess(file_path)
    if kind is None:
        kind, ext = mimetypes.guess_type(file_path)
        return kind
    return kind.mime
    
    

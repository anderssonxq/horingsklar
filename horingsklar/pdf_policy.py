"""One source of PDF bounds, including encoded transport and UI limits."""
import json
from .common import PROJECT_ROOT

POLICY=json.loads((PROJECT_ROOT/'config/pdf-product-policy.json').read_bytes())


def limits():
    encoded=4*((POLICY['max_file_bytes']+2)//3)
    return {**POLICY,'max_base64_chars':encoded,
        'max_upload_body_bytes':encoded+POLICY['upload_metadata_bytes'],
        'max_mapping_chars':POLICY['max_pages']*(len(str(POLICY['max_original_page_number']))+3)}

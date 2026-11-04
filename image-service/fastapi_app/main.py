import base64
import traceback
import mimetypes
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, Response, UploadFile, Form,Query
from utils.random import get_random_id
from Minio.object import MinioClient
from logs.log import LogCheck


m = MinioClient()
app = FastAPI()
l = LogCheck()

@app.get("/get_all_file")
def get_all_file(bucket_name: str = Query(...)):
    try:
        m.chek_minio_bucket(bucket_name)
        list_images = m.get_all_minio_object(bucket_name)
        return list_images
    except Exception as e:
        l.error_log(e)
        traceback.print_exc()
        return {"error": f"{type(e).__name__}: {str(e)} "}



@app.get("/get_file")
def get_image(key: str, bucket_name: str):
    try:
        list_obj = m.get_list_obj_minio_bucket(key, bucket_name)
        img_name = m.cheak_minio_object(key,list_obj)
        if img_name != None:
            img_name = str(img_name)
            img = m.get_minio_object(img_name,bucket_name)
            media_type = mimetypes.guess_type(img_name)[0] or "application/octet-stream"
            return Response(content=img, media_type=media_type, status_code=200)
        else:
            raise HTTPException(status_code=404, detail="File not found")
    except HTTPException:
        raise
    except Exception as e:
        l.error_log(e)
        return {"error": str(e)}
@app.delete("/delete_image")
def delete_image(bucket_name: str = Query(...),
    img_name: str = Query(...)):
    try:
        if m.delete_minio_object(bucket_name,img_name):
            return Response(status_code=204)
        return Response(status_code=404)
    except Exception as e:
        l.error_log(e)
        print(f"error: {str(e)}")
        return Response(status_code=500)


@app.post("/upload")
def upload_photo(file: UploadFile = File(...),bucket_name: str = Form(...)):
    key = get_random_id()
    original_name = file.filename
    suffix = Path(original_name).suffix
    final_name = f"{key}{suffix}"
    try:
        m.chek_minio_bucket(bucket_name)

        file_data = file.file.read()
        file_size = len(file_data)

        m.upload_minio_bucket(bucket_name,final_name,
                            file_data,file_size,
                            file)
        return {
            "key": key,
            "bucket": bucket_name,
            "content": final_name,
            "content_type": file.content_type
                }
    except Exception as e:
        l.error_log(e)
        return {"error": str(e)}

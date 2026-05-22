import requests
srv='http://127.0.0.1:5000'
# upload existing QR image
with open('qr/qr_templates/table_1.png','rb') as f:
    files={'image': f}
    resp=requests.post(srv+'/api/upload_image', files=files)
    print('upload status', resp.status_code, resp.text)
    if resp.status_code==200:
        filename=resp.json().get('filename')
        data={'name':'Test Pizza','price':9.5,'category':'Plat','type':'cuisine','image':filename}
        r2=requests.post(srv+'/api/products', json=data)
        print('add product status', r2.status_code, r2.text)
    
print('done')

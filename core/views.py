import json,mimetypes
from django.http import HttpResponse,JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from .service import ROOT,api
@ensure_csrf_cookie
def page(request,name):
    f=ROOT/'web'/name
    return HttpResponse(f.read_bytes(),content_type=mimetypes.guess_type(f.name)[0] or 'application/octet-stream')
def endpoint(request,action):
    try:
        if len(request.body)>16384: raise ValueError('Request too large')
        result=api('/api/'+action+'/',request.method,json.loads(request.body) if request.method=='POST' else None)
        r=JsonResponse(result)
    except LookupError:r=JsonResponse({'error':'Not found'},status=404)
    except (ValueError,KeyError,TypeError) as e:r=JsonResponse({'error':str(e)},status=400)
    r['Cache-Control']='no-store';return r

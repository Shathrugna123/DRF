from django.shortcuts import render
from.models import Person
from.serializer import Personserializer
from rest_framework.renderers import JSONRenderer
from django.http import HttpResponse, JsonResponse
import io
from rest_framework.parsers import JSONParser
from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from django.shortcuts import get_object_or_404

# Create your views here.
@csrf_exempt
def singleobj(request,id):
    data = get_object_or_404(Person, id=id)
    #put
    if request.method == "PUT":
        json = request.body
        strem = io.BytesIO(json)
        parse = JSONParser().parse(strem)
        serializer = Personserializer(data,data=parse)

        if serializer.is_valid():
            serializer.save()
            return JsonResponse({'update':'done'})
        else:
            return JsonResponse(serializer.errors, status = status.HTTP_400_BAD_REQUEST)
        #patch
    elif request.method == "PATCH":
        JSON = request.body
        stream = io.BytesIO(JSON)
        parse = JSONParser().parse(stream)
        serializer = Personserializer(data,data=parse)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse({'update':'done'})
        else:
            return JsonResponse(serializer.errors, status = status.HTTP_400_BAD_REQUEST)
    serializer =Personserializer(data)
    return JsonResponse(serializer.data)

@csrf_exempt
def multipleobj(request):
    if request.method == "POST":
        json=request.body 
        stream= io.BytesIO(json)
        parser= JSONParser().parse(stream)
        serializer = Personserializer(data=parser)
        if serializer.is_valid():
            serializer.save()
            res={'msg':'Data Created'}
            json_data = JSONRenderer().render(res)
            return HttpResponse(json_data,content_type ='application/json', status = status.HTTP_201_CREATED)
        else:
            json_data = JSONRenderer().render(serializer.errors)
            return HttpResponse(json_data, status = status.HTTP_400_BAD_REQUEST, content_type ='application/json')
        
    data = Person.objects.all()
    serializer =Personserializer(data,many=True)
    return JsonResponse(serializer.data, safe=False)
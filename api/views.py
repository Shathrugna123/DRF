from django.http import HttpResponse
from django.shortcuts import render
from.models import Person
from .serializer import Personserializer, personmodernserializer
from rest_framework.renderers import JSONRenderer
import io
from rest_framework.parsers import JSONParser
from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response
# Create your views here.
@csrf_exempt
@api_view(['GET','PUT','PATCH'])
def singleobj(request,id):
    data = get_object_or_404(Person, id=id)
    #put
    if request.method == "PUT":
        parsed_data =request.data
        serializer = personmodernserializer(data,data=parsed_data)

        if serializer.is_valid():
            serializer.save()
            return Response({'update':'done'})
        else:
            return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)
        #patch
    elif request.method == "PATCH":
        
        parsed_data =request.data
        serializer = personmodernserializer(data,data=parsed_data)
        if serializer.is_valid():
            serializer.save()
            return Response({'update':'done'})
        else:
            return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)

    if request.method == "GET":
        serializer =personmodernserializer(data)
        return Response(serializer.data)

@csrf_exempt
@api_view(['GET','POST'])
def multipleobj(request):
    if request.method == "POST":
        parsed_data =request.data
        serializer = personmodernserializer(data=parsed_data)
        if serializer.is_valid():
            serializer.save()
            res={'msg':'Data Created'}
            json_data = JSONRenderer().render(res)
            return HttpResponse(json_data,content_type ='application/json', status = status.HTTP_201_CREATED)
        else:
            json_data = JSONRenderer().render(serializer.errors)
            return HttpResponse(json_data, status = status.HTTP_400_BAD_REQUEST, content_type ='application/json')
    if request.method == "GET":

        data = Person.objects.all()
        serializer =personmodernserializer(data,many=True)
        return Response(serializer.data, status = status.HTTP_200_OK)
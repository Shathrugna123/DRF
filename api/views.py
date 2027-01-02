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
from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
# Create your views here.


@api_view(['GET','PUT','PATCH'])
def singleobj(request,id):
    data = get_object_or_404(Person, id=id)
    #put
    if request.method == "PUT":
        parsed_data =request.data
        serializer = personmodernserializer(data,data=parsed_data)

        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'update':'done'})
        #patch
    elif request.method == "PATCH":
        
        parsed_data =request.data
        serializer = personmodernserializer(data,data=parsed_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'update':'done'})
        

    if request.method == "GET":
        serializer =personmodernserializer(data)
        return Response(serializer.data)

@api_view(['GET','POST'])
def multipleobj(request):

    if request.method == "POST":
        parsed_data =request.data
        serializer = personmodernserializer(data=parsed_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        res={'msg':'Data Created'}
        json_data = JSONRenderer().render(res)
        return HttpResponse(json_data,content_type ='application/json', status = status.HTTP_201_CREATED)
      
    elif request.method == "GET":

        data = Person.objects.all()
        serializer =personmodernserializer(data,many=True)
        return Response(serializer.data, status = status.HTTP_200_OK)


class MultipleObjAPIView(GenericAPIView):
    queryset = Person.objects.all()
    serializer_class = personmodernserializer
    def get (self,request):
        
        data = Person.objects.all()
        serializer =personmodernserializer(data,many=True)
        return Response(serializer.data, status = status.HTTP_200_OK)

    def post (self,request):
        
        parsed_data =request.data
        serializer = personmodernserializer(data=parsed_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        res={'msg':'Data Created'}
        json_data = JSONRenderer().render(res)
        return HttpResponse(json_data,content_type ='application/json', status = status.HTTP_201_CREATED)
      


class SingleObjAPIView(APIView):
    def get (self,request,id):
        data = get_object_or_404(Person, id=id)
        serializer =personmodernserializer(data)
        return Response(serializer.data)

    def put (self,request,id):
        data = get_object_or_404(Person, id=id)
        parsed_data =request.data
        serializer = personmodernserializer(data,data=parsed_data)

        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'update':'done'})

    def patch (self,request,id):
        data = get_object_or_404(Person, id=id)
        parsed_data =request.data
        serializer = personmodernserializer(data,data=parsed_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'update':'done'})
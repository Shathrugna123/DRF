# Django REST Framework (DRF) --- Complete Video Notes + Code

> Personal study notes for the full course: **[Django REST Framework
> Full Course -- Build REST APIs from Beginner to
> Pro](https://www.youtube.com/watch?v=dMCAHncMFQM)**\
> Channel: ProgrammingWithSingh\
> Purpose: understand the concepts, remember why each file exists, and
> be able to build the API again without blindly copying code.

------------------------------------------------------------------------

## 1. What this course teaches

Django is mainly used to build web applications. Django REST Framework
(DRF) adds tools for building **Web APIs**.

An API lets another application communicate with your backend:

-   A browser frontend can request data.
-   A mobile application can request the same data.
-   Another backend can communicate with your service.
-   The server can return JSON instead of an HTML page.

The course covers:

1.  REST and HTTP basics
2.  Django and DRF project setup
3.  Models and admin
4.  Serializers, serialization and deserialization
5.  Parsing incoming JSON
6.  Create, update and partial update
7.  `ModelSerializer`
8.  Function-based API views
9.  DRF `Request` and `Response`
10. Content negotiation and browsable API
11. Class-based API views
12. Generic views and mixins
13. Concrete generic views
14. Token authentication
15. Permissions
16. User registration and logout
17. Pagination
18. A multi-user To-Do API project

## 2. The big picture: how a REST API works

Imagine a To-Do application.

A user opens the frontend and asks to see their tasks. The frontend
sends an HTTP request to Django. Django checks the request, reads the
database, converts the Python data into JSON, and sends a response.

``` text
Frontend / Postman
       |
       | HTTP request (GET /api/tasks/)
       v
Django URL configuration
       |
       v
DRF View
       |
       | asks for data
       v
Django Model / Database
       |
       | Python model objects
       v
Serializer
       |
       | JSON-compatible data
       v
DRF Response
       |
       v
Frontend / Postman
```

**Remember the responsibility of each part:**

  Part             Responsibility
  ---------------- -------------------------------------------------
  Model            Defines database structure
  Serializer       Converts data and validates incoming data
  View             Decides what happens for a request
  URL              Connects an endpoint to a view
  Authentication   Identifies the user
  Permission       Decides whether that user may perform an action
  Response         Sends data and an HTTP status code

## 3. REST and HTTP methods

REST is an architectural style for designing network APIs. A REST-style
API commonly uses URLs to identify resources and HTTP methods to
describe the operation.

Example resource: `tasks`

  HTTP method   Meaning                       Example
  ------------- ----------------------------- ------------------------
  GET           Read data                     `GET /api/tasks/`
  POST          Create data                   `POST /api/tasks/`
  PUT           Replace/update a resource     `PUT /api/tasks/3/`
  PATCH         Partially update a resource   `PATCH /api/tasks/3/`
  DELETE        Delete a resource             `DELETE /api/tasks/3/`

### PUT vs PATCH

Suppose a task has:

``` json
{
  "title": "Study Django",
  "completed": false
}
```

A `PUT` request generally sends the complete representation:

``` json
{
  "title": "Study DRF",
  "completed": true
}
```

A `PATCH` request can send only the field to change:

``` json
{
  "completed": true
}
```

### Common status codes

  Status   Meaning                 When it is used
  -------- ----------------------- ------------------------------------------
  200      OK                      Successful request
  201      Created                 Resource created
  204      No Content              Successful request with no response body
  400      Bad Request             Invalid input
  401      Unauthorized            Authentication is missing or invalid
  403      Forbidden               Authenticated user lacks permission
  404      Not Found               Resource does not exist
  500      Internal Server Error   Unexpected server-side failure

Do not return `200` for every situation. Choose a status code that
describes what happened.

## 4. Project setup

The commands below use Windows PowerShell.

``` powershell
# Create a project folder and enter it
mkdir drf-learning
cd drf-learning

# Create a virtual environment
python -m venv django

# Activate it
.\django\Scripts\Activate.ps1

# Install Django and DRF
pip install django djangorestframework

# Create a Django project in the current folder
django-admin startproject config .

# Create an app
python manage.py startapp tasks

# Apply initial database migrations
python manage.py migrate

# Start the development server
python manage.py runserver
```

If PowerShell blocks virtual-environment activation, use the activation
method permitted by your machine's execution policy, or activate the
environment from your IDE.

### Add DRF and the app

In `config/settings.py`, add both apps to `INSTALLED_APPS`:

``` python
INSTALLED_APPS = [
    # Django apps...
    "rest_framework",
    "tasks",
]
```

**Why?** Django must know that the application and DRF are part of the
project.

## 5. Create a model

A model describes the structure of data stored in the database.

`tasks/models.py`

``` python
from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="tasks"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
```

What these fields mean:

-   `ForeignKey`: connects each task to one user.
-   `on_delete=models.CASCADE`: when that user is deleted, their related
    tasks are deleted.
-   `related_name="tasks"`: lets you access a user's tasks with
    `user.tasks.all()`.
-   `CharField`: short text with a maximum length.
-   `TextField`: longer text.
-   `BooleanField`: true/false value.
-   `auto_now_add=True`: stores the creation time when the row is first
    created.

Create and apply migrations:

``` powershell
python manage.py makemigrations
python manage.py migrate
```

Register the model in `tasks/admin.py`:

``` python
from django.contrib import admin
from .models import Task

admin.site.register(Task)
```

Create an admin account if needed:

``` powershell
python manage.py createsuperuser
```

## 6. What is a serializer?

A Django model instance is a Python object. An API usually needs to send
JSON to a client.

A **serializer** performs two related jobs:

1.  **Serialization:** converts model/Python data into JSON-compatible
    primitive data.
2.  **Deserialization:** accepts incoming data, validates it, and
    prepares it for saving.

Example model object:

``` python
task = Task.objects.get(id=1)
```

The serializer can represent it as:

``` json
{
  "id": 1,
  "title": "Study DRF",
  "description": "Understand serializers",
  "completed": false
}
```

A serializer does not itself send the HTTP response. The view normally
uses the serializer and returns a DRF `Response`.

## 7. Create a basic Serializer

`tasks/serializers.py`

``` python
from rest_framework import serializers


class TaskSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(
        required=False,
        allow_blank=True
    )
    completed = serializers.BooleanField(default=False)

    def create(self, validated_data):
        return Task.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.title = validated_data.get("title", instance.title)
        instance.description = validated_data.get(
            "description", instance.description
        )
        instance.completed = validated_data.get(
            "completed", instance.completed
        )
        instance.save()
        return instance
```

Add the missing model import at the top:

``` python
from .models import Task
```

### Understand the important serializer attributes

  Attribute            Meaning
  -------------------- --------------------------------------------------
  `read_only=True`     Returned in output, not expected as client input
  `required=False`     Client may omit the field
  `allow_blank=True`   Empty string is accepted
  `default=False`      Value used when no value is supplied
  `validated_data`     Input after validation

### Validate incoming data

``` python
serializer = TaskSerializer(data=request.data)

if serializer.is_valid():
    print(serializer.validated_data)
else:
    print(serializer.errors)
```

The order matters:

1.  Pass incoming data to the serializer.
2.  Call `is_valid()`.
3.  If valid, use `validated_data`.
4.  Save or process the data.
5.  Return a response.

Never use `serializer.save()` before successful validation.

## 8. Serialization: model object to JSON-compatible data

``` python
task = Task.objects.get(id=1)

serializer = TaskSerializer(task)

print(serializer.data)
```

For multiple objects, pass `many=True`:

``` python
tasks = Task.objects.all()

serializer = TaskSerializer(tasks, many=True)

print(serializer.data)
```

**Why `many=True`?** One model instance is one object. A queryset
contains multiple objects, so the serializer must know it is handling a
collection.

## 9. Deserialization: incoming data to a validated Python representation

A client sends JSON:

``` json
{
  "title": "Learn serializers",
  "description": "Practice DRF",
  "completed": false
}
```

In a DRF view:

``` python
serializer = TaskSerializer(data=request.data)

if serializer.is_valid():
    task = serializer.save()
```

`request.data` contains parsed request data. `validated_data` contains
data after serializer validation.

### JSON parsing

DRF's request handling parses supported request formats. For a JSON
request, DRF commonly uses `JSONParser`.

You normally do not need to manually call `JSONParser` in every API
view. DRF's `Request` object handles parsing based on the request
content type and configured parsers.

## 10. Create and update using a Serializer

The following is a learning example of the logic. The `Task` model and
serializer imports are required.

``` python
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Task
from .serializers import TaskSerializer


@api_view(["GET", "POST"])
def task_list(request):
    if request.method == "GET":
        tasks = Task.objects.all()
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)

    if request.method == "POST":
        serializer = TaskSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
```

Update one task:

``` python
@api_view(["GET", "PUT", "PATCH", "DELETE"])
def task_detail(request, pk):
    try:
        task = Task.objects.get(pk=pk)
    except Task.DoesNotExist:
        return Response(
            {"error": "Task not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        serializer = TaskSerializer(task)
        return Response(serializer.data)

    if request.method == "PUT":
        serializer = TaskSerializer(task, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == "PATCH":
        serializer = TaskSerializer(
            task,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == "DELETE":
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

**Important:** `partial=True` allows omitted fields during a partial
update. Without it, required fields may cause validation errors.

## 11. ModelSerializer

`ModelSerializer` is a shortcut for serializers that are closely
connected to Django models. It can automatically generate fields and
default create/update behavior.

`tasks/serializers.py`

``` python
from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "completed",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
```

You can also use:

``` python
fields = "__all__"
```

But be careful: `__all__` exposes every model field. In a real API,
explicitly choosing fields is often safer.

### Serializer vs ModelSerializer

  -----------------------------------------------------------------------
  `Serializer`                        `ModelSerializer`
  ----------------------------------- -----------------------------------
  Fields are defined manually         Fields can be generated from a
                                      model

  Create/update logic may need to be  Default create/update behavior is
  written                             provided

  Useful for non-model data and       Useful for model-backed APIs
  custom representations              

  More control over every detail      Less repetitive code
  -----------------------------------------------------------------------

## 12. Function-Based API Views

A function-based API view uses `@api_view`.

``` python
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def hello_api(request):
    return Response({"message": "Hello from DRF"})
```

The decorator makes a normal Python function work as a DRF API view.

A function can support more than one method:

``` python
@api_view(["GET", "POST"])
def example_api(request):
    if request.method == "GET":
        return Response({"message": "This is GET"})

    if request.method == "POST":
        return Response({"received": request.data})
```

Use this style when the endpoint is small and the explicit method logic
is easy to understand.

## 13. DRF Request and Response

### Request

DRF provides a `Request` object with useful API features.

``` python
request.data
request.query_params
request.user
request.auth
```

-   `request.data`: parsed body data, commonly from POST, PUT or PATCH.
-   `request.query_params`: query-string values, such as
    `?completed=true`.
-   `request.user`: authenticated user, or the anonymous user when
    unauthenticated.
-   `request.auth`: authentication information, when provided by the
    authentication class.

### Response

``` python
from rest_framework.response import Response
from rest_framework import status

return Response(
    {"message": "Created"},
    status=status.HTTP_201_CREATED
)
```

DRF chooses the appropriate renderer based on content negotiation.

## 14. Content negotiation and Browsable API

**Content negotiation** is how DRF selects a response representation
based on what the client says it can accept.

For example:

-   A client can request JSON using `Accept: application/json`.
-   The browser may show DRF's browsable HTML interface.

The **Browsable API** is a browser-based interface for exploring
endpoints and trying requests. It is useful during development and
debugging. It is not a replacement for a frontend application.

## 15. `raise_exception=True`

Instead of manually returning serializer errors in every view:

``` python
serializer.is_valid(raise_exception=True)
```

DRF raises a validation exception when the data is invalid. Its default
exception handling returns an appropriate error response, usually HTTP
400.

Example:

``` python
serializer = TaskSerializer(data=request.data)
serializer.is_valid(raise_exception=True)
serializer.save()
return Response(serializer.data, status=status.HTTP_201_CREATED)
```

This reduces repeated error-handling code.

## 16. Class-Based API Views

A class-based view groups HTTP methods into methods on a class.

``` python
from rest_framework.views import APIView
from rest_framework.response import Response


class HelloAPIView(APIView):

    def get(self, request):
        return Response({"message": "Hello from APIView"})

    def post(self, request):
        return Response({"received": request.data})
```

Connect it in `tasks/urls.py`:

``` python
from django.urls import path
from .views import HelloAPIView

urlpatterns = [
    path("hello/", HelloAPIView.as_view(), name="hello"),
]
```

`as_view()` converts the class into a callable view that Django's URL
system can use.

### Function-Based View vs APIView

  -----------------------------------------------------------------------
  Function-Based View                 APIView
  ----------------------------------- -----------------------------------
  Uses `@api_view`                    Inherits from `APIView`

  Uses `if request.method == ...`     Uses `get()`, `post()`, `put()`
                                      methods

  Simple endpoints                    Useful when class structure is
                                      helpful

  Function-oriented                   Class-oriented
  -----------------------------------------------------------------------

## 17. Generic API Views and Mixins

Generic views and mixins reduce repeated CRUD code.

A mixin provides a reusable action, such as listing, creating,
retrieving, updating, or deleting objects.

Common mixins:

  Mixin                  Purpose
  ---------------------- ---------------------
  `ListModelMixin`       List objects
  `CreateModelMixin`     Create an object
  `RetrieveModelMixin`   Retrieve one object
  `UpdateModelMixin`     Update an object
  `DestroyModelMixin`    Delete an object

Example:

``` python
from rest_framework import generics, mixins
from .models import Task
from .serializers import TaskSerializer


class TaskListCreateView(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    generics.GenericAPIView
):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)
```

The mixin supplies the action. `GenericAPIView` supplies common behavior
such as queryset and serializer handling. The HTTP methods connect
requests to those actions.

## 18. Concrete Generic Views

DRF provides ready-made generic views for common patterns.

``` python
from rest_framework import generics
from .models import Task
from .serializers import TaskSerializer


class TaskListCreateView(generics.ListCreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
```

The first class supports:

-   `GET /tasks/` --- list
-   `POST /tasks/` --- create

The second supports:

-   `GET /tasks/1/` --- retrieve
-   `PUT /tasks/1/` --- update
-   `PATCH /tasks/1/` --- partial update
-   `DELETE /tasks/1/` --- delete

This is shorter because DRF has already implemented the common behavior.

## 19. Token Authentication

Authentication answers: **Who is making this request?**

Token authentication gives a user a token after login. The client sends
that token with later API requests.

``` text
User submits username + password
             |
             v
       Login endpoint
             |
             v
       Credentials checked
             |
             v
       Token returned
             |
             v
Client stores token and sends it with API requests
             |
             v
Authorization: Token <token>
```

### Enable token authentication

In `config/settings.py`:

``` python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
]
```

Apply migrations:

``` powershell
python manage.py migrate
```

Configure DRF:

``` python
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
}
```

Add the built-in token endpoint in the project's main `config/urls.py`:

``` python
from django.urls import path, include

urlpatterns = [
    # ...
    path("api-auth/", include("rest_framework.urls")),
    path("api/token/", include("rest_framework.authtoken.urls")),
]
```

The exact login/token endpoint setup can vary depending on the course's
implementation. The key concept is that the client receives a token and
sends it in the `Authorization` header.

Example request header:

``` http
Authorization: Token 0123456789abcdef0123456789abcdef
```

**Security note:** use HTTPS in production. Do not put tokens in public
repositories, screenshots, or logs. Token authentication is not the same
thing as JWT authentication.

## 20. Permissions

Authentication identifies the requester. Permissions decide what the
requester is allowed to do.

For example:

-   An anonymous visitor may be allowed to view public data.
-   A logged-in user may be allowed to create a task.
-   A user should not be allowed to read another user's private task.

Require a logged-in user:

``` python
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response


class PrivateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"message": "You are logged in"})
```

You can set a default permission policy in `settings.py`:

``` python
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}
```

When you set this globally, endpoints are protected by default. Add
explicit permission classes to endpoints that should be public.

### Important: filter data by user

A permission check alone does not automatically filter a queryset to the
current user.

For a multi-user task API, use:

``` python
def get_queryset(self):
    return Task.objects.filter(user=self.request.user)
```

This is essential. Without user-specific filtering, one authenticated
user might be able to access another user's records.

When creating a task, assign the owner on the server:

``` python
def perform_create(self, serializer):
    serializer.save(user=self.request.user)
```

Do not trust a client to choose the owner by sending an arbitrary
`user_id`.

## 21. User registration

Registration creates a new user account. Passwords must be stored using
Django's password hashing system, not as plain text.

A simple serializer:

``` python
from django.contrib.auth.models import User
from rest_framework import serializers


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
        )
        return user
```

A basic registration view:

``` python
from rest_framework import generics
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
from .serializers import RegisterSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
```

`create_user()` hashes the password correctly. Do not use
`User.objects.create(password=...)` for normal password creation.

## 22. Logout and token deletion

With DRF's built-in token authentication, a simple logout strategy is to
delete the current token.

``` python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.user.auth_token.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

After deletion, that token can no longer authenticate requests. The user
can log in again to receive a new token.

## 23. Pagination

Pagination divides a large list into smaller pages.

Without pagination, an endpoint might return thousands of records in one
response. This can waste bandwidth and slow down clients.

Example response:

``` json
{
  "count": 45,
  "next": "http://127.0.0.1:8000/api/tasks/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Learn DRF",
      "completed": false
    }
  ]
}
```

Configure page-number pagination in `config/settings.py`:

``` python
REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS":
        "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}
```

Now clients can request:

``` text
GET /api/tasks/?page=1
GET /api/tasks/?page=2
```

## 24. Final project: multi-user To-Do REST API

The final project combines the main concepts.

### Features

-   Register a user
-   Log in and receive a token
-   Create tasks
-   List the logged-in user's tasks
-   Retrieve one task
-   Update a task
-   Partially update a task
-   Delete a task
-   Prevent users from accessing other users' tasks
-   Paginate task results

### Suggested app structure

This is a clean example structure. Adapt it to the project you already
have rather than creating duplicate apps.

``` text
project/
│
├── manage.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
│
└── tasks/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── urls.py
    └── migrations/
```

### Final task serializer

`tasks/serializers.py`

``` python
from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "completed",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
```

### User-specific task views

`tasks/views.py`

``` python
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Task
from .serializers import TaskSerializer


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)
```

Notice the important security behavior: both views filter by the current
user. If a task belongs to a different user, it is not in this queryset,
so the detail endpoint returns 404 rather than exposing it.

### App URLs

`tasks/urls.py`

``` python
from django.urls import path
from .views import TaskListCreateView, TaskDetailView

urlpatterns = [
    path("tasks/", TaskListCreateView.as_view(), name="task-list-create"),
    path("tasks/<int:pk>/", TaskDetailView.as_view(), name="task-detail"),
]
```

### Project URLs

`config/urls.py`

``` python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("tasks.urls")),
]
```

### Run the project

``` powershell
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## 25. Test the API with Postman

Use Postman or another HTTP client.

  Action                  Method   URL
  ----------------------- -------- --------------------------------------
  List your tasks         GET      `http://127.0.0.1:8000/api/tasks/`
  Create a task           POST     `http://127.0.0.1:8000/api/tasks/`
  View one task           GET      `http://127.0.0.1:8000/api/tasks/1/`
  Replace a task          PUT      `http://127.0.0.1:8000/api/tasks/1/`
  Change part of a task   PATCH    `http://127.0.0.1:8000/api/tasks/1/`
  Delete a task           DELETE   `http://127.0.0.1:8000/api/tasks/1/`

For create, send JSON such as:

``` json
{
  "title": "Revise DRF",
  "description": "Understand each layer",
  "completed": false
}
```

For authenticated endpoints, add this header:

``` http
Authorization: Token YOUR_TOKEN_HERE
Content-Type: application/json
```

Do not literally send `YOUR_TOKEN_HERE`; replace it with the token
returned by your login/token endpoint.

## 26. Common mistakes and how to debug them

### 1. App not added to `INSTALLED_APPS`

Django may not discover the app's models or migrations correctly. Add
the app name to settings.

### 2. Forgot migrations

After changing a model:

``` powershell
python manage.py makemigrations
python manage.py migrate
```

### 3. Forgot `many=True`

Use `many=True` when serializing a queryset or list of objects.

### 4. Forgot `is_valid()`

Validate incoming data before calling `save()`.

### 5. Used `PUT` when you wanted a partial update

Use `PATCH` and `partial=True` when only some fields are being changed.

### 6. Forgot `.as_view()`

Class-based views need `.as_view()` in URL patterns.

### 7. Used `.all` instead of `.all()`

QuerySet methods such as `Task.objects.all()` must be called with
parentheses. Also make sure you are calling `.all()` on a
manager/queryset, not on a function.

### 8. `request.data` is empty or parsing fails

Check the request method, body, and `Content-Type`. For JSON, use
`Content-Type: application/json` and send valid JSON.

### 9. Every user can see every task

Filter the queryset by `self.request.user`. Authentication alone does
not isolate records.

### 10. Token authentication fails

Check that `rest_framework.authtoken` is installed, migrations were
applied, the token is valid, and the header is exactly:

``` http
Authorization: Token <token>
```

## 27. Video chapter map

Use these timestamps to revisit the original explanation.

  Timestamp   Topic
  ----------- ---------------------------------------
  00:00:00    Course introduction
  00:01:23    What is REST and REST API?
  00:02:18    Why REST APIs?
  00:05:41    HTML vs JSON
  00:06:51    Core principles of REST
  00:09:22    Uniform interface
  00:13:04    What is DRF?
  00:15:42    Project setup and virtual environment
  00:18:03    Install DRF
  00:19:40    Model and admin registration
  00:24:18    What are serializers?
  00:28:48    First serializer
  00:32:51    Serialization
  00:38:50    Python data to JSON
  00:42:32    Deserialization
  00:44:10    JSONParser
  00:50:46    Create method
  01:04:34    PUT and PATCH
  01:18:41    ModelSerializer
  01:26:26    Function-based API views
  01:33:34    Request and Response
  01:38:35    Content negotiation
  01:43:25    `raise_exception`
  01:46:29    Browsable API
  01:51:10    Class-based API views
  01:59:31    Generic views and mixins
  02:09:05    Concrete view classes
  02:12:17    Token authentication explained
  02:14:51    Token authentication and login
  02:22:50    `IsAuthenticated` permission
  02:34:04    User registration
  02:40:04    Logout and token deletion
  02:43:17    Pagination
  02:49:21    Final multi-user To-Do API

## 28. Self-test: can you explain these without looking?

-   [ ] What problem does an API solve?
-   [ ] What is the difference between Django and DRF?
-   [ ] What is a REST resource?
-   [ ] Explain GET, POST, PUT, PATCH and DELETE.
-   [ ] What is serialization?
-   [ ] What is deserialization?
-   [ ] Why do we need serializers?
-   [ ] What is the difference between `Serializer` and
    `ModelSerializer`?
-   [ ] Why do we call `is_valid()`?
-   [ ] What is `validated_data`?
-   [ ] Why do we use `many=True`?
-   [ ] What is the difference between `APIView` and `@api_view`?
-   [ ] What do generic views and mixins do?
-   [ ] What is authentication?
-   [ ] What is permission?
-   [ ] Why is `IsAuthenticated` used?
-   [ ] Why must a multi-user API filter records by `request.user`?
-   [ ] What is token authentication?
-   [ ] Why do we need pagination?
-   [ ] What is the difference between 401 and 403?

## 29. Recommended order for revision

Do not rewatch the whole course repeatedly. Rebuild the same small API
in this order:

1.  Create a model and migrate it.
2.  Write a serializer.
3.  Build GET and POST using `@api_view`.
4.  Add PUT, PATCH and DELETE.
5.  Rebuild the endpoints using `APIView`.
6.  Rebuild them using generic views.
7.  Add registration and token authentication.
8.  Add permissions and user-specific querysets.
9.  Add pagination.
10. Test every endpoint in Postman.

The goal is not to memorize code. The goal is to understand why a
request passes through URLs, views, serializers, models and permissions.

------------------------------------------------------------------------

## References

-   [Original full course
    video](https://www.youtube.com/watch?v=dMCAHncMFQM)
-   [Official Django REST Framework
    documentation](https://www.django-rest-framework.org/)
-   [DRF
    serializers](https://www.django-rest-framework.org/api-guide/serializers/)
-   [DRF views](https://www.django-rest-framework.org/api-guide/views/)
-   [DRF generic
    views](https://www.django-rest-framework.org/api-guide/generic-views/)
-   [DRF
    authentication](https://www.django-rest-framework.org/api-guide/authentication/)
-   [DRF
    permissions](https://www.django-rest-framework.org/api-guide/permissions/)
-   [DRF
    pagination](https://www.django-rest-framework.org/api-guide/pagination/)

> **Important:** These are explanatory study notes and a coherent
> reference implementation based on the course topics, not a verbatim
> transcript or an exact copy of the instructor's source files. Compare
> names and code with your own project before pasting anything. The
> examples use a `Task` model to make the concepts easier to follow.

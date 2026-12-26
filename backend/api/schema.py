import graphene
import graphql_jwt
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from graphene_django.types import DjangoObjectType
from graphql import GraphQLError
from graphql_jwt.decorators import login_required

from .images import image_link, save_image
from .models import Task, UserImage


# Define a Task type for GraphQL
class TaskType(DjangoObjectType):
    class Meta:
        model = Task
        fields = ("id", "title", "description", "completed")


# Define a User type for GraphQL
class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("id", "username", "email")


# Define an uploaded image type for GraphQL
class UserImageType(DjangoObjectType):
    image_url = graphene.String(required=True)

    class Meta:
        model = UserImage
        fields = ("id", "upload_date")

    def resolve_image_url(self, info):
        return image_link(self)


# Create a Query class that returns all tasks and the images of the signed-in user
class Query(graphene.ObjectType):
    tasks = graphene.List(TaskType)
    my_images = graphene.List(graphene.NonNull(UserImageType), required=True)

    def resolve_tasks(self, info, **kwargs):
        return Task.objects.all()

    @login_required
    def resolve_my_images(self, info, **kwargs):
        return UserImage.objects.filter(user=info.context.user).order_by("-upload_date")


# Mutation for registering a new user
class Register(graphene.Mutation):
    user = graphene.Field(UserType)

    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)
        email = graphene.String(required=True)

    def mutate(self, info, username, password, email):
        user = User(username=username, email=email)
        try:
            user.full_clean(exclude=["password"])
            validate_password(password, user)
            user.set_password(password)
            with transaction.atomic():
                user.save()
        except ValidationError as error:
            raise GraphQLError(" ".join(error.messages))
        except IntegrityError:
            raise GraphQLError("A user with that username already exists.")
        return Register(user=user)


# Mutation for uploading images
class UploadImage(graphene.Mutation):
    success = graphene.Boolean()
    image_url = graphene.String()

    class Arguments:
        image = graphene.String(required=True)

    @login_required
    def mutate(self, info, image):
        user_image = save_image(info.context.user, image)
        return UploadImage(success=True, image_url=image_link(user_image))


# Combine all mutations
class Mutation(graphene.ObjectType):
    register = Register.Field()
    upload_image = UploadImage.Field()
    token_auth = graphql_jwt.ObtainJSONWebToken.Field()


# Define the schema with both Query and Mutation
schema = graphene.Schema(query=Query, mutation=Mutation)

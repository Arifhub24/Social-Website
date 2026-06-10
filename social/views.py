from django.shortcuts import render
from django.http import HttpResponse, HttpRequest
from . models import SocialUser, Profile, Post, Like, Comment
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
import sqlite3
from datetime import date
from django.db.utils import IntegrityError
# Create your views here.

# Models to dict (use serializers for professional cases)

def StringToDate(strDate):
    y, m, d = map(int, strDate.split('-'))
    bd = date(y, m, d)
    return bd


############################################

# converts SocialUser Model to a dictionary
# use serializers for professional cases

def user_to_dict(user: SocialUser):
    """Converts SocialUser model to a dictionary (just like serializer)"""
    return {
        'id' : user.id,
        'first_name' : user.first_name,
        'last_name' : user.last_name,
        'password' : user.password,
        'birthdate' : user.birthdate,
        'phone_number' : user.phone_number,
        'email' : user.email,
        'created_at' : user.created_at,
    }




def validate_user_data(request):
    """checks if the request body has valid required data to create a new user"""
    body = json.loads(request.body)
    data = {}
    try:
        assert "first_name" in body and len(body["first_name"].strip()) >= 2
        data["first_name"] = body['first_name']
        assert "last_name" in body and len(body["last_name"].strip()) >= 2
        data["last_name"] = body['last_name']
        assert "email" in body and "@" in body['email']
        data["email"] = body['email']
        assert "password" in body and len(body['password'].strip()) >= 4
        data["password"] = body['password']
        assert "phone_number" in body and len(body['phone_number']) >= 10
        data["phone_number"] = body['phone_number']
        assert "birthdate" in body and body['birthdate'] and len(list(map(int, body['birthdate'].split("-")))) == 3
        data["birthdate"] = StringToDate(body['birthdate'])
        return {"ok": data}
    except AssertionError as e:
        return {"error": "an assertion error"}

@csrf_exempt
@require_http_methods(["POST"])
def create_user(request):
    """"creates a new user and return it"""
    validated = validate_user_data(request)
    if "error" in validated:
        return JsonResponse({"error":validated["error"]}, status=400)
    else:
        try:
            data = validated['ok']
            user = SocialUser.objects.create(
                first_name=data["first_name"],
                last_name=data["last_name"],
                password=data["password"],
                birthdate=data["birthdate"],
                phone_number=data["phone_number"],
                email=data["email"],
            )
            user.save()
            return JsonResponse(user_to_dict(user), status=200)
        except Exception as e:
            return JsonResponse({"error":str(e)}, status=400)
        

@csrf_exempt
@require_http_methods(["GET"])
def get_user(request):
    body = json.loads(request.body)
    try:
        user = SocialUser.objects.get(id=body['id'])
        return JsonResponse(user_to_dict(user), status=200)
    except Exception as e:
        return JsonResponse({"error":str(e)}, status=404)

# ################################################################

def profile_to_dict(profile: Profile):
    """returns a dictionary representation of a profile object"""
    return {
        'id': profile.id,
        'username': profile.username,
        'user' : profile.user.email,
        'active': profile.active,
    }

def validate_profile_data(request):
    """checks if the request has valid and required data to create a new profile"""
    body = json.loads(request.body)
    data = {}
    try:
        assert "username" in body
        data['username'] = body['username']
        assert "user" in body
        data['user'] = body["user"]
        return {"ok": data}
    except AssertionError as e:
        return {"error" : "and assertion error"}
    

# later, the create_profile function will be connected to create_user function with a signalled
# when create user is called, the create profile function will be called with it

@csrf_exempt
@require_http_methods(["POST"])
def create_profile(request):
    """"Creates a profile for a user"""
    validated = validate_profile_data(request)
    if 'error' in validated:
        return JsonResponse(validated, status=401)
    
    else:
        data = validated["ok"]
        try:
            user = SocialUser.objects.get(id=data['user'])
            profile = Profile.objects.create(
                username=data['username'], 
                user=user, 
                active=True, 
                image=None)
            profile.save()
            return JsonResponse(profile_to_dict(profile), status=200)
        
        except Exception as e:
            return JsonResponse({"error":str(e)}, status=400)
        

@csrf_exempt
@require_http_methods(['GET'])
def get_profile(request):
    body = json.loads(request.body)
    try:
        profile = Profile.objects.get(id=body['id'])
        return JsonResponse(profile_to_dict(profile), status=200)
    except Exception as e:
        return JsonResponse({"error":str(e)}, status=404)

# ############################################################

def post_to_dict(post: Post):
    return {
        'id' : post.id,
        'post_profile': str(post.profile),
        'post_type': post.post_type,
        'post_title' : post.post_title,
        'likes' : Like.objects.filter(post=post).count(),
        'comments' : Comment.objects.filter(post=post).count(),
        'post_date' : post.post_date,
    }


def validate_post_data(request) -> dict:
    body = json.loads(request.body)
    data = {}

    try:
        assert 'post_type' in body and body['post_type'] in {"normal", "survery", "election"}
        data['post_type'] = body['post_type']
        assert 'profile' in body
        data['profile'] = body['profile']
        assert 'post_title' in body and body['post_title'] != ""
        data['post_title'] = body['post_title']
        if 'post_text' in body:
            data['post_text'] = body['post_text']
        else:
            data['post_text'] = ''
        
        if 'post_image' in body:
            data['post_image'] = body['post_image']
        else:
            data['post_image'] = None
        
        return {"ok": data}
    except Exception as e:
        return {"error", str(e)}

        
    


@csrf_exempt
@require_http_methods(['POST'])
def create_post(request):
    validated = validate_post_data(request)
    if 'error' in validated:
        return JsonResponse(validated, status=401)
    
    else:
        try:
            data = validated['ok']
            profile = Profile.objects.get(id=data['profile'])
            post = Post.objects.create(
                post_title=data['post_title'],
                profile=profile,
                post_text=data['post_text'],
                post_image=data['post_image'],
                post_type = data['post_type'],
                )
            post.save()
            return JsonResponse(post_to_dict(post), status=200)
        
        except Exception as e:
            return JsonResponse({"error":str(e)}, status=400)



##############################################################




@csrf_exempt
@require_http_methods(["GET"])
def profile_posts_view(request):
    data = json.loads(request.body)

    try:
        profile = Profile.objects.get(id=data['profile'])
        posts = Post.objects.filter(profile=profile)
        data = [post_to_dict(post) for post in posts]
        return JsonResponse(data, safe=False)
            
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)



@csrf_exempt
@require_http_methods(["GET"])
def get_post(request):
    data = json.loads(request.body)
    try:
        post = Post.objects.get(id=data['id'])
        return JsonResponse(post_to_dict(post), status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

#################################################################

def like_to_dict(like:Like) -> dict:
    return {
        "id": like.id,
        "profile":like.profile.__str__(),
        "post": like.post.__str__(),
        'created_at':like.created_at
    }


def validate_like_data(request):
    body = json.loads(request.body)
    data = {}
    try:
        assert 'profile' in body
        profile = Profile.objects.get(id=body['profile'])
        data["profile"] = profile

        assert 'post' in body
        post = Post.objects.get(id=body['post'])
        data['post'] = post
        return {"ok":data}

    except AssertionError as e:
        return {"error": str(e)}


@csrf_exempt
@require_http_methods(["POST"])
def like_post(request):
    validated = validate_like_data(request)
    if 'error' in validated:
        return JsonResponse(validated, status=401)

    data = validated['ok']
    try:
        like = Like.objects.create(
            **data
        )
        like.save()
        return JsonResponse(like_to_dict(like), status=200)
    except IntegrityError:
        like = Like.objects.get(post=data['post'], profile=data['profile'])
        details = {"profile":like.profile.username, "post":like.post.id, 'like':False}
        like.delete()
        return JsonResponse(details, status=200)
    except Exception as e:
        return JsonResponse({"error": str(3)}, status=200)


#############################################################

def comment_to_dict(comment:Comment) -> dict:
    return {
        "id": comment.id,
        "profile": "comment.profile",
        "post": "comment.post",
        "content": comment.content,
        "created_at":comment.created_at
    }


def validate_comment_data(request):
    body = json.loads(request.body)
    data = {}
    try:
        assert "profile" in body
        data['profile'] = Profile.objects.get(id=body['profile'])
        assert "post" in body
        data['post'] = Post.objects.get(id=body['post'])
        assert 'content' in body and body['content'].strip() != ""
        data['content'] = body['content']
        return {"ok": data}
    except AssertionError:
        return {"error": "an assertion error"}
    except Exception as e:
        return {"error", str(e)}
  


@csrf_exempt
@require_http_methods(['POST'])
def create_comment(request):
    validated = validate_comment_data(request)
    if 'error' in validated:
        return JsonResponse(validated, 401)
    
    else:
        data = validated['ok']
        try:
            comment = Comment.objects.create(**data)
            comment.save()
            return JsonResponse(comment_to_dict(comment), status=200)
        except IntegrityError:
            comment = Comment.objects.get(profile=data['profile'], post=data['post'])
            comment.content = data['content']
            comment.save()
            return JsonResponse(comment_to_dict(comment), status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
        
    

def home_view(request):
    return HttpResponse("<h1>Welcome to myOrg</h1>")



#############################################################

@csrf_exempt
@require_http_methods(['GET'])
def get_all_objects(request):
    body = json.loads(request.body)
    if body.get("user") != "ArifAliyar" or body.get("password") != "ArifAliyar":
        return JsonResponse({"error": "unauthorized user, only admin has permission"})
    if body.get("model").lower() not in ['socialuser', "post", "comment", "like", 'profile']:
        return JsonResponse({"error": "model not exists"})
    else:
        try:
            model = body.get("model")
            objects = None
            if model == "socialuser":
                users = SocialUser.objects.all()
                objects = {count:user_to_dict(user) for count, user in enumerate(users)}
            elif model == "post":
                posts = Post.objects.all()
                print(posts)
                objects = {count:post_to_dict(post) for count, post in enumerate(posts)}
            elif model == "comment":
                comments = Comment.objects.all()
                objects = {count:comment_to_dict(comment) for count, comment in enumerate(comments)}
            elif model == "like":
                likes = Like.objects.all()
                objects = {count:like_to_dict(like) for count, like in enumerate(likes)}
            elif model == "profile":
                profiles = Profile.objects.all()
                objects = {count:profile_to_dict(profile) for count, profile in enumerate(profiles)}
            else:
                return JsonResponse({"error": f"NO Such Model ({model}) Exists"}, 400)
            return JsonResponse(objects, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
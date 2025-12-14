from django.shortcuts import render,redirect,HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode,urlsafe_base64_encode
from .utils import TokenGenerator,generate_token
from django.utils.encoding import force_bytes, force_str, DjangoUnicodeDecodeError
from django.core.mail import EmailMessage
from django.conf import settings
from django.views.generic import View
from django.contrib.auth import authenticate,login,logout
# Create your views here.
def signup(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['pass1']
        confirm_password = request.POST['pass2']

        # Check if passwords match
        if password != confirm_password:
            messages.warning(request, "Passwords do not match")
            return render(request, 'authentication/signup.html')  # ✅ Correct template path

        # Check if user already exists
        if User.objects.filter(username=email).exists():         # ✅ Safer check
            messages.info(request, "Email is taken")
            return render(request, 'authentication/signup.html')  # ✅ Reload page with message

        # Create new user
        user = User.objects.create_user(username=email, email=email, password=password)  # ✅ Correct usage
        user.is_active=False
        user.save()
        email_subject="Active Your Account"
        message=render_to_string('authentication/activate.html',{
            'user':user,
            'domain':'127.0.0.1:8000',
            'uid':urlsafe_base64_encode(force_bytes(user.pk)),
            'token':generate_token.make_token(user)
        })

        email_message = EmailMessage(email_subject,message,settings.EMAIL_HOST_USER,[email])
        email_message.send()
        messages.success(request,"Activate your account by clicking the kink in your gmail.")
        return redirect('/auth/login/')

        #messages.success(request, "User created successfully!")
         #return redirect('/auth/login/')                            # ✅ Redirect instead of HttpResponse

    # GET request
    return render(request, 'authentication/signup.html')

class ActivateAccountView(View):
    def get(self,request,uidb64,token):
        try:
            uid=force_str(urlsafe_base64_decode(uidb64))
            user=User.objects.get(pk=uid)
        except Exception as identifier:
            user=None
        if user is not None and generate_token.check_token(user,token):
            user.is_active=True
            user.save()
            messages.info(request,"Account Activated Successfully")
            return redirect('/auth/login')
        return render(request,"authentication/activatefail.html")

def handlelogin(request):
    if request.method == "POST":
        username = request.POST['email']
        userpassword = request.POST['pass1']
        myuser = authenticate(username=username, password=userpassword)

        if myuser is not None:
            login(request, myuser)
            messages.success(request, "Login Success")
            return redirect('index')  # redirect to home page
        else:
            messages.error(request, "Invalid Credentials")
            return redirect('handlelogin')

    return render(request, "authentication/login.html")


def handlelogout(request):
    logout(request)
    messages.info(request,"Lgout Success")
    return redirect('/auth/login')



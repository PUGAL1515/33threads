# accounts/views.py
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.db import transaction

from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from rest_framework_simplejwt.tokens import RefreshToken

from .models import Product, ProductVariant, Review, Offer
from .serializers import (
    ProductSerializer,
    ReviewSerializer,
    OfferSerializer,
)

# -------------------- #
# Serializers (if you don't have separate ones for variants, create them)
# If you already have VariantSerializer in serializers.py, remove this section and import it.
from rest_framework import serializers

class ProductVariantSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProductVariant
        fields = ['id', 'product', 'color', 'size', 'stock', 'sku', 'image', 'image_url']
        read_only_fields = ['product', 'image']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class ProductWithVariantsSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(many=True, read_only=True)
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'offer_price', 'is_best_seller', 'is_active', 'variants']
        # context should pass request for building absolute URIs


# -------------------- #
#  HTML PAGE VIEWS (kept simple)
# -------------------- #
def home_view(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


def collections_view(request):
    products = Product.objects.all()
    return render(request, 'collections.html', {'products': products})


def addproduct_view(request):
    # Simple HTML form view — prefer using the API for full features
    if request.method == "POST":
        # For quick admin add via HTML form (no variants)
        Product.objects.create(
            name=request.POST.get("name"),
            price=request.POST.get("price"),
            offer_price=request.POST.get("offer_price") or None,
            is_best_seller=bool(request.POST.get("is_best_seller")),
            is_active=True
        )
        messages.success(request, "Product added!")
        return redirect("home")
    return render(request, 'addproduct.html')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        confirm = request.POST['confirm_password']

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return render(request, 'signup.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, 'signup.html')

        User.objects.create_user(username=username, password=password)
        messages.success(request, "Account created successfully!")
        return redirect('login')
    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        user = authenticate(request,
                            username=request.POST['username'],
                            password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, "Invalid username or password")
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# -------------------- #
#  API: PRODUCTS (List, Create, Retrieve, Update, Delete)
# -------------------- #

@api_view(['GET'])
@permission_classes([AllowAny])
def api_product_list(request):
    """
    Returns all products with their variants.
    """
    products = Product.objects.all().order_by('-id')
    serializer = ProductWithVariantsSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_product_detail(request, pk):
    """
    Returns product with variants. (GET)
    """
    product = get_object_or_404(Product, pk=pk)
    serializer = ProductWithVariantsSerializer(product, context={'request': request})
    return Response(serializer.data)


# accounts/views.py → REPLACE THIS VIEW ONLY

@csrf_exempt
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@permission_classes([AllowAny])  # or AllowAny while testing
def api_create_product(request):
    """
    Fully working endpoint for React AddProduct form
    """
    try:
        with transaction.atomic():
            # Basic fields
            name = request.POST.get('name')
            price = request.POST.get('price')
            offer_price = request.POST.get('offer_price') or None
            description = request.POST.get('description', '')
            is_best_seller = request.POST.get('is_best_seller') == 'true'

            if not name or not price:
                return Response({"detail": "Name and price are required."}, status=400)

            # Create Product
            product = Product.objects.create(
                name=name.strip(),
                description=description.strip(),
                price=price,
                offer_price=offer_price,
                is_best_seller=is_best_seller,
                is_active=True
            )

            # Parse variants from JSON string
            variants_json = request.POST.get('variants', '[]')
            try:
                variants_data = json.loads(variants_json)
            except json.JSONDecodeError as e:
                return Response({"detail": f"Invalid variants JSON: {e}"}, status=400)

            if not isinstance(variants_data, list):
                return Response({"detail": "variants must be a list"}, status=400)

            # Create variants + attach images
            for index, variant_data in enumerate(variants_data):
                color = variant_data.get('color', '').strip()
                size = variant_data.get('size')
                stock = int(variant_data.get('stock', 0) or 0)

                if not color:
                    continue  # skip empty

                variant = ProductVariant.objects.create(
                    product=product,
                    color=color,
                    size=size if size else None,
                    stock=stock
                )

                # Attach image if exists
                file_key = f'image_{index}'
                if file_key in request.FILES:
                    variant.image = request.FILES[file_key]
                    variant.save()

            # Return full product with variants
            serializer = ProductWithVariantsSerializer(product, context={'request': request})
            return Response(serializer.data, status=201)

    except Exception as e:
        # This will show you the real error in React
        import traceback
        traceback.print_exc()
        return Response({"detail": str(e)}, status=500)

@api_view(['PATCH', 'DELETE', 'GET'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
@permission_classes([AllowAny])  # Change to IsAdminUser for admin-only
def api_update_delete_product(request, pk):
    """
    GET -> return product
    PATCH -> update product fields and manage variants
        - Accepts same 'variants' JSON array. For existing variant include "id" to update.
        - To delete variants send delete_variant_ids as JSON list in the form.
        - Images for incoming variants use image_<index> keys (index in the incoming variants list)
    DELETE -> deletes product and variants
    """
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'GET':
        serializer = ProductWithVariantsSerializer(product, context={'request': request})
        return Response(serializer.data)

    if request.method == 'DELETE':
        product.delete()
        return Response(status=204)

    # PATCH
    with transaction.atomic():
        # Update basic product fields
        name = request.POST.get('name')
        if name is not None:
            product.name = name.strip()
        if 'description' in request.POST:
            product.description = request.POST.get('description', '')
        if 'price' in request.POST:
            product.price = request.POST.get('price') or product.price
        if 'offer_price' in request.POST:
            product.offer_price = request.POST.get('offer_price') or None
        if 'is_best_seller' in request.POST:
            product.is_best_seller = request.POST.get('is_best_seller') in ['1', 'true', 'True', 'on']
        if 'is_active' in request.POST:
            product.is_active = request.POST.get('is_active') in ['1', 'true', 'True', 'on']
        product.save()

        # Delete variants if requested
        delete_ids_json = request.POST.get('delete_variant_ids', '[]')
        try:
            delete_ids = json.loads(delete_ids_json)
            if isinstance(delete_ids, list):
                ProductVariant.objects.filter(id__in=delete_ids, product=product).delete()
        except json.JSONDecodeError:
            pass

        # Handle incoming variants (update/create). We'll parse JSON list similar to create.
        variants_json = request.POST.get('variants', '[]')
        try:
            variants = json.loads(variants_json)
            if not isinstance(variants, list):
                variants = []
        except json.JSONDecodeError:
            variants = []

        for idx, v in enumerate(variants):
            vid = v.get('id')  # existing variant id (optional)
            color = v.get('color', '').strip()
            size = v.get('size') if v.get('size') is not None else None
            stock = int(v.get('stock', 0) or 0)
            sku = v.get('sku', None)

            # File key mapping: image_<idx>
            file_key = f'image_{idx}'
            file_obj = request.FILES.get(file_key)

            if vid:
                # Update existing
                try:
                    variant = ProductVariant.objects.get(pk=vid, product=product)
                    variant.color = color or variant.color
                    variant.size = size or variant.size
                    variant.stock = stock
                    if sku is not None:
                        variant.sku = sku
                    if file_obj:
                        variant.image = file_obj
                    variant.save()
                except ProductVariant.DoesNotExist:
                    # skip or create new if id invalid
                    continue
            else:
                # Create new variant
                variant = ProductVariant(product=product, color=color, size=size, stock=stock, sku=sku or '')
                if file_obj:
                    variant.image = file_obj
                variant.save()

        serializer = ProductWithVariantsSerializer(product, context={'request': request})
        return Response(serializer.data, status=200)


# -------------------- #
# Variant-specific endpoints
# -------------------- #
@api_view(['PATCH', 'DELETE', 'GET'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
@permission_classes([AllowAny])  # set IsAdminUser if needed
def api_variant_detail(request, pk):
    """
    GET -> returns variant
    PATCH -> update variant fields and image
    DELETE -> delete variant
    """
    variant = get_object_or_404(ProductVariant, pk=pk)

    if request.method == 'GET':
        ser = ProductVariantSerializer(variant, context={'request': request})
        return Response(ser.data)

    if request.method == 'DELETE':
        variant.delete()
        return Response(status=204)

    # PATCH
    data = request.data
    color = data.get('color')
    size = data.get('size')
    stock = data.get('stock')
    sku = data.get('sku')

    if color is not None:
        variant.color = color
    if size is not None:
        variant.size = size
    if stock is not None:
        try:
            variant.stock = int(stock)
        except Exception:
            pass
    if sku is not None:
        variant.sku = sku

    # image replacement (multipart)
    if 'image' in request.FILES:
        variant.image = request.FILES['image']

    variant.save()
    return Response(ProductVariantSerializer(variant, context={'request': request}).data)


# -------------------- #
#  SEARCH
# -------------------- #
@api_view(['GET'])
@permission_classes([AllowAny])
def search_products(request):
    q = request.GET.get('q', '').strip()
    if not q:
        return Response([])
    # Search by product name or variant color or variant sku
    products = Product.objects.filter(name__icontains=q).distinct()[:20]
    serializer = ProductWithVariantsSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


# -------------------- #
#  BEST SELLERS
# -------------------- #
@api_view(['PATCH'])
@permission_classes([AllowAny])  # change to admin permission
def update_product_best_seller(request, pk):
    product = get_object_or_404(Product, pk=pk)
    is_best_seller = request.data.get('is_best_seller', False)
    product.is_best_seller = bool(is_best_seller)
    product.save()
    serializer = ProductWithVariantsSerializer(product, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def best_sellers_api(request):
    products = Product.objects.filter(is_best_seller=True).order_by('-id')[:8]
    serializer = ProductWithVariantsSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)


# -------------------- #
#  REVIEWS (kept from your old file)
# -------------------- #
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_reviews(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'GET':
        reviews = Review.objects.filter(product=product).order_by('-created_at')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=200)

    if request.method == 'POST':
        data = {"text": request.data.get("text"), "rating": request.data.get("rating")}
        serializer = ReviewSerializer(data=data)
        if serializer.is_valid():
            serializer.save(product=product, user=request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_all_reviews(request):
    reviews = Review.objects.all().order_by('-created_at')
    serializer = ReviewSerializer(reviews, many=True)
    return Response(serializer.data, status=200)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def api_delete_review(request, pk):
    review = Review.objects.filter(pk=pk).first()
    if not review:
        return Response({"error": "Review not found"}, status=404)
    review.delete()
    return Response({"message": "Review deleted"}, status=204)


# -------------------- #
#  AUTH (kept from your old file)
# -------------------- #
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    data = request.data
    if User.objects.filter(username=data.get('username', '')).exists():
        return Response({'error': 'Username already exists'}, status=400)
    user = User.objects.create_user(
        username=data['username'],
        email=data.get('email', ''),
        password=data['password']
    )
    return Response({'message': 'User created successfully'}, status=201)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response({'error': 'Username and password required'}, status=400)
    user = authenticate(username=username, password=password)
    if user:
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'username': user.username,
        })
    return Response({'error': 'Invalid credentials'}, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    return Response({
        'username': request.user.username,
        'email': request.user.email
    })


@api_view(['POST'])
def admin_login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if user and user.is_staff:
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'username': user.username
        })
    return Response({'detail': 'Invalid credentials or not admin'},
                    status=status.HTTP_401_UNAUTHORIZED)


# -------------------- #
#  OFFERS (kept)
# -------------------- #
class OfferGetView(APIView):
    def get(self, request):
        offer, _ = Offer.objects.get_or_create(id=1)
        ser = OfferSerializer(offer)
        return Response(ser.data)


class OfferSetView(APIView):
    ADMIN_TOKEN = "7a8b9c0d1e2f3g4h5i6j7k8l9m0n1o2p3q4r5s6t"
    def post(self, request):
        auth = request.headers.get("Authorization")
        if auth != self.ADMIN_TOKEN:
            return Response({"detail": "Invalid admin token"}, status=401)
        offer = get_object_or_404(Offer, id=1)
        ser = OfferSerializer(offer, data=request.data, partial=True)
        if ser.is_valid():
            ser.save()
            return Response({"detail": "Offers updated", "data": ser.data})
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

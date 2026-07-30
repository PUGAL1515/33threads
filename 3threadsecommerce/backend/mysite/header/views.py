# header/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from .models import HeroSection
from .serializers import HeroSectionSerializer


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def heroes_list(request):
    # --------------------
    # GET: List all heroes
    # --------------------
    if request.method == 'GET':
        heroes = HeroSection.objects.all().order_by('-created_at')
        serializer = HeroSectionSerializer(heroes, many=True)
        data = serializer.data

        # Build full image URLs
        for item in data:
            if item.get('image'):
                item['image'] = request.build_absolute_uri(item['image'])

        return Response(data)

    # --------------------
    # POST: Create new hero
    # --------------------
    elif request.method == 'POST':
        serializer = HeroSectionSerializer(data=request.data)
        if serializer.is_valid():
            hero = serializer.save()
            response_data = serializer.data
            if response_data.get('image'):
                response_data['image'] = request.build_absolute_uri(response_data['image'])
            return Response(response_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def hero_detail(request, pk):
    try:
        hero = HeroSection.objects.get(pk=pk)
    except HeroSection.DoesNotExist:
        return Response({'error': 'Hero not found'}, status=status.HTTP_404_NOT_FOUND)

    hero.delete()
    return Response({'message': 'Hero deleted successfully'}, status=status.HTTP_204_NO_CONTENT)

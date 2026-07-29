from email import message

import requests
from django.shortcuts import render 
from django.contrib import messages
import datetime
# Create your views here.
def home (request):
    if 'city' in request.POST:
        city = request.POST['city']
    else:
        city = 'Pune'  # Default city if none provided

    url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid=3209800e0582dda1221c0420c5bf811b'
    PARAMS = { 'units': 'metric' }
    API_KEY = 'AIzaSyDSfzLcxbIOyBsVL_eV17Re05RFJqWVDt8'
    SEARCH_ENGINE_ID = '42a7183c0b8284677'

    query = city + "1920x1080"
    page=1
    start= (page-1) * 10 + 1
    searchType = 'image'
    city_url = f'https://www.googleapis.com/customsearch/v1?key={API_KEY}&cx={SEARCH_ENGINE_ID}&q={query}&searchType={searchType}&start={start}'  

    data = requests.get(city_url).json()
    print(data)
    count =1
    search_items = data.get("items")
    image_url = search_items[1]['link']
    try:
            data= requests.get(url,params=PARAMS).json()
            description = data['weather'][0]['description']
            icon = data['weather'][0]['icon']
            temp = data['main']['temp']
            day = datetime.date.today()
        
            return render (request,'weatherapp/index.html',{'description':description,'icon':icon,'temp':temp,'day':day,'city':city,'exception_occurred':False,'image_url':image_url})
    except:
            exception_occurred = True
            messages.error(request, 'Entered data is not available to API')
            day = datetime.date.today()
            return render (request,'weatherapp/index.html',{'description':'clearsky','icon':'01d','temp':25,'day':day,'city':'indore','exception_occurred':True})
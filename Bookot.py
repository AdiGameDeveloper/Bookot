#So, I'm just checking if it is working great or not. 
from bs4 import BeautifulSoup
from curl_cffi import requests



bookhtml=requests.get('https://www.goodreads.com/book/show/54906250-project-hail-mary', impersonate="edge101")
booksoup=BeautifulSoup(bookhtml.text,'lxml')



title=booksoup.find('h1').text
print(title)
author=booksoup.find('h3',class_="Text Text__title3 Text__regular").text.split(',')[0]
print(author)
Pagecount=booksoup.find('div',class_="FeaturedDetails").p.text
print(Pagecount)
readerrating=booksoup.find('div',class_="RatingStatistics__rating").text
readerratingcount=booksoup.find('div', class_="RatingStatistics__meta").text
print(readerrating)
print(readerratingcount)
genres=booksoup.find('div',class_="BookPageMetadataSection__genres").text
print(genres)
description=booksoup.find('div',class_="BookPageMetadataSection__description").text
print(description)


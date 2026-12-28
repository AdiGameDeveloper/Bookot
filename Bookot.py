#So, I'm just checking if it is working great or not. 
from bs4 import BeautifulSoup
from curl_cffi import requests



bookhtml=requests.get('https://www.goodreads.com/en/book/show/54493401-project-hail-mary', impersonate="chrome")
if bookhtml.status_code==200:
    genreset=set()
    booksoup=BeautifulSoup(bookhtml.text,'lxml')
    cover=booksoup.find("img",class_="ResponsiveImage").get("src")
    print(cover)
    title=booksoup.find('h1').text
    print(title)
    author=booksoup.find('h3',class_="Text Text__title3 Text__regular").text.split(',')[0]
    print(author)
    Pagecount=booksoup.find('div',class_="FeaturedDetails").p.text
    print(Pagecount)
    rating=booksoup.find('div',class_="RatingStatistics__rating").text
    ratingcount=booksoup.find('span', attrs={"data-testid":"ratingsCount"}).text
    reviewcount=booksoup.find('span', attrs={"data-testid":"reviewsCount"}).text
    print(rating)
    print(ratingcount)
    print(reviewcount)
    rawgenres=booksoup.find_all('span', class_="BookPageMetadataSection__genreButton")
    for singlegenre in rawgenres:
        genreset.add(singlegenre.text)
    print(genreset)
    description=booksoup.find('div',class_="DetailsLayoutRightParagraph__widthConstrained").get_text("\n\n", strip=True)
    print(description)

else:
    print(f"Error: {bookhtml.status_code}")

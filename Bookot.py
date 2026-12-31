 
from bs4 import BeautifulSoup
from curl_cffi import requests
from ddgs import DDGS
import time
from ddgs.exceptions import DDGSException 
from curl_cffi.requests.errors import RequestsError
query=input("Enter the name of the Book:   ").lower()
initial=time.perf_counter()
backends=["yahoo", "duckduckgo", "brave", "bing","yahoo", "duckduckgo", "brave", "bing"]
bookURL=None
flagged=False
banned_list=[
    "set", "series", "volume", "volumes", "vol",
    "trilogy", "duology", "omnibus", "boxset", "bookset",
    "boxed", "collection", "collections", "collected",
    "anthology", "anthologies", "compilation", "compendium",
    "summary", "summaries", "guide", "sparknotes", "supersummary",
    "analysis", "recap", "synopsis", "workbook", "companion",
    "abridged", "adaptation", "retelling", "annotated"
    ]
#backends=["yahoo"]
for backend_ in backends:
    #print(backend_)
    start=time.perf_counter()
    try:
        bookURLlist=DDGS().text(f"site:goodreads.com {query} goodreads", backend=backend_, max_results=10)
        #print(bookURLlist)
        for bookURL in bookURLlist:
            if ("goodreads.com/en/book/show" in bookURL.get("href") or "goodreads.com/book/show" in bookURL.get("href")):

                for ban in banned_list:
                    if ban in bookURL.get("href").lower() and not (ban in query):
                        flagged=True
                        print("Flagged!")
                        print(f"{ban} in {bookURL.get("href")}")
                        break

                    else: 
                        flagged=False
                if flagged==False:
                    bookURL=bookURL.get("href")
                    success=time.perf_counter()
                    #print(f"Successful in : {success-start:.2f}s")
                    print(bookURL)
                    break
                else: 
                    bookURL=None
            else: 
                 bookURL=None
        if isinstance(bookURL,str):
            break
    except DDGSException:
            failed=time.perf_counter()
            #print(f"Failed in {failed-start:.2f}s")
            continue
    #Gotta add some code so it stops when no book is found!
if bookURL==None:
    print("No books goes by that name!")

    

        

    
        
print(f"{backend_} took {(time.perf_counter()-initial):.2f}s to fetch the link")
if bookURL!=None:
    for attempt in range(3):
        try:    
            bookhtml=requests.get(bookURL, impersonate="chrome")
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
                print(bookhtml.status_code)
                print(bookhtml.headers.get("x-amzn-waf-action"))
                print(bookhtml.headers.get("cf-mitigated"))
            break
        except RequestsError as e:
            print(f"{e}\n On attempt {attempt+1}")


last=time.perf_counter()


print(f"Results in : {last-initial:.2f}s")
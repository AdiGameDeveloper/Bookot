 
import time
import os
import asyncio
import html
from bs4 import BeautifulSoup
from curl_cffi import requests
from ddgs import DDGS
from ddgs.exceptions import DDGSException 
from curl_cffi.requests.errors import RequestsError
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

from dotenv import load_dotenv
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="I'm a bot, please talk to me!")  
    print("start")

async def book(update:Update,context:ContextTypes.DEFAULT_TYPE):

    query=" ".join(context.args).strip().lower()

    if not query:
        print("No query given")

    else:
        
        print(query)
        info=await asyncio.to_thread(get_info,query)
        if info==None:
            await context.bot.send_message(chat_id=update.effective_chat.id, text="Server error. Wait for around 30 second and try again. Shall be fixed permanently soon")
        else:
            await context.bot.send_photo(chat_id=update.effective_chat.id,photo=info.get("cover"))
            await context.bot.send_message(chat_id=update.effective_chat.id,parse_mode="HTML", text= f"<b>Title:</b> {html.escape(info.get("title"))}\n\n<b>Author:</b> {html.escape(info.get("author"))}\n\n<b>Genre:</b> {html.escape(", ".join(info.get("genreset")))}\n\n<b>Page Count:</b> {html.escape(info.get("pagecount"))}\n\n<b>Rating:</b> {html.escape(info.get("rating"))} ({html.escape(info.get("ratingcount"))} and {html.escape(info.get("reviewcount"))})\n\n\n<b>Descripiton:</b> \n\n{html.escape(info.get("description"))}")

def get_info(query):
    #query=input("Enter the name of the Book:   ").lower()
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
                    pagecount=booksoup.find('div',class_="FeaturedDetails").p.text
                    print(pagecount)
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

                    
                    description_raw=booksoup.find('div',class_="DetailsLayoutRightParagraph__widthConstrained")
                    description_br_references=description_raw.find_all("br")

                    for i in range(len(description_br_references)):
                        description_br_references[i].replace_with("\n")
                    
                    
                    description=description_raw.get_text()
                    print(description)
                    return {"cover":cover,"title":title,"author":author,"pagecount":pagecount,"rating":rating,"ratingcount":ratingcount,"reviewcount":reviewcount,"genreset":genreset,"description":description}
                else:
                    print(f"Error: {bookhtml.status_code}")
                    print(bookhtml.status_code)
                    print(bookhtml.headers.get("x-amzn-waf-action"))
                    print(bookhtml.headers.get("cf-mitigated"))
                    return None
                break
            except RequestsError as e:
                print(f"{e}\n On attempt {attempt+1}")

    last=time.perf_counter()

    print(f"Results in : {last-initial:.2f}s")

    

if __name__ =='__main__':
    load_dotenv('Bookot.env')
    TOKEN=os.getenv("BOT_TOKEN")
    application=ApplicationBuilder().token(TOKEN).build()

    start_handler=CommandHandler('start',start)
    book_handler=CommandHandler('book',book)
    application.add_handler(start_handler)
    application.add_handler(book_handler)
    application.run_polling()


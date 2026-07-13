import webbrowser
import urllib.parse


def open_google():
    webbrowser.open("https://www.google.com")


def open_youtube():
    webbrowser.open("https://www.youtube.com")


def open_gmail():
    webbrowser.open("https://mail.google.com")


def open_github():
    webbrowser.open("https://github.com")


def open_chatgpt():
    webbrowser.open("https://chatgpt.com")


def open_linkedin():
    webbrowser.open("https://www.linkedin.com")


def search_google(query):
    url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
    webbrowser.open(url)


def search_youtube(query):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
    webbrowser.open(url)
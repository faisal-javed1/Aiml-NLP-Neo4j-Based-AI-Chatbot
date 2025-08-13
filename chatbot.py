from glob import glob
import aiml 
from autocorrect import Speller
import requests
from flask import request,jsonify,render_template,Blueprint,Flask
from bs4 import BeautifulSoup
from website import creat_app
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk import pos_tag
from nltk.corpus import wordnet,stopwords
import userData
import os
from collections import Counter
import database 
import datetime
import re
from py2neo import Graph,Node,Relationship
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import spacy
from nltk import Tree
from nltk.corpus import stopwords

nltk.download('vader_lexicon')
nlp = spacy.load("en_core_web_sm")

sid = SentimentIntensityAnalyzer()
app = creat_app()
spell = Speller()
k = aiml.Kernel()
chat = []
wh_family = ['who','whom','what','when','where','which','why','whose','how','could','would','do','does','should','was','were','is','am','are','will','shall']

k.setBotPredicate("name", "Mentor Bot")
k.setBotPredicate("email", "faisal311j@gmail.com")
k.setBotPredicate("botmaster", "Faisal Javed")
k.setBotPredicate("master", "Faisal Javed")
k.setBotPredicate("country", "Pakistan")
k.setBotPredicate("nationality", "Pakistani")



def read_files():
    path = "D:\PFAI Chatbot\MyBot"
    for name in glob(path + r"\*"):
        k.learn(name)


def get_ip():
    ip = requests.get('https://api.ipify.org').content.decode('utf8')
    return ip
def getResponse(query):
    while True:
        response = k.respond(query)
        if response:
            return (str(response))
        else:
            return (str(":)"))

def remove_special_characters(string):
    translation_table = str.maketrans('', '', "!@#$%^&*(){}[]<>?.,:;/\\|`~")
    cleaned_string = string.translate(translation_table)
    return cleaned_string

def can_be_answered_through_web_scraping(sentence):
    web_scraping_keywords = ['meant', 'who','what', 'when', 'where', 'why', 'definition of', 'meaning of', 'what', 'should', 'where', 'which', 'does']
    adv = ['your', 'my', 'you']
    for keyword in web_scraping_keywords:
        if keyword in sentence.lower():
            return True
    return False

def can_be_answered_through_wordnet(word_token):
    if 'meaning' in word_token or 'define' in word_token or 'definition' in word_token or 'meant' in word_token:
        last_word = word_token[-1]
        if pos_tag([last_word])[0][1].startswith('N') or pos_tag([last_word])[0][1].startswith('V'):
            return last_word
    return False

def tok_format(tok):
    return "_".join([tok.orth_, tok.tag_])

def to_nltk_tree(node):
    if node.n_lefts + node.n_rights > 0:
        return Tree(tok_format(node), [to_nltk_tree(child) for child in node.children])
    else:
        return tok_format(node)

def find_root_node(sentence):
    print('Sentence',sentence)
    text = ' '.join([word for word in sentence.split() if word not in stopwords.words('english')])
    doc = nlp(text)
    for root_verb in doc:
        if root_verb.tag_ in ["VBD", "VB", "VBG", "VBZ", "VBP", "VBN", "NN"]: 
            for subject in root_verb.children:
                if subject.dep_ == "nsubj":
                    referenced_name = get_referenced_name(subject)
                    verbs = [root_verb.text]
                    left_entities = [w.text for w in root_verb.lefts if w.tag_ in ["NNP", "NNPS", "NNS", "PRP", "PRP$"]]
                    right_entities = [x.text for x in root_verb.rights if x.tag_ in ["NNP", "NN", "NNPS", "NNS", "PRP"]]
                    if left_entities and right_entities and verbs:
                        database.create_social_network(left_entities,right_entities,verbs)
                        break
                    print(left_entities, verbs, right_entities)
                    break


def get_referenced_name(pronoun_token):
    if pronoun_token.text.lower() in ["he", "she"]:
        for ancestor in pronoun_token.ancestors:
            if ancestor.ent_type_ in ["PERSON", "ORG"]:
                return ancestor.text
    return pronoun_token.text

def get_sentiment(chat_message):
    chat_list = sent_tokenize(chat_message)
    sent_list = []
    for chat in chat_list:
        if "User: " in chat:
            index = chat.find("Bot")
            chat = chat[0:index-1]
            chat = chat.replace("User: ","")
            sentiment_scores = sid.polarity_scores(chat)
            sentiment_polarity = sentiment_scores['compound']

            if sentiment_polarity >= 0.05:
                sentiment_label = 'Happy'
            elif sentiment_polarity <= -0.05:
                sentiment_label = 'Sad'
            else:
                sentiment_label = 'Neutral'
            sent_list.append(sentiment_label)
    counter = Counter(sent_list)
    most_common_element = max(counter, key=counter.get)
    return most_common_element

import requests
from bs4 import BeautifulSoup

def web_scrap_general(query):
    try:
        # URL encode the query properly for a search
        query = query.replace(" ", "+")
        url = f"https://www.google.com/search?q={query}"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        print(f"Fetching URL: {url}")
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an exception for HTTP errors

        soup = BeautifulSoup(response.text, 'html.parser')
        print(f"Soup object created: {soup}")

        # Example: Extracting the first result title
        result_title = soup.find('h3')
        if result_title:
            print(f"Result title: {result_title.text}")
            return result_title.text
        else:
            return "No results found. Try refining your query."

    except requests.RequestException as e:
        return f"An error occurred while fetching the data: {e}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time

def google_search_selenium(query):
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in headless mode (without opening a window)
    
    # Path to your WebDriver (replace with the correct path on your system)
    service = Service("path/to/chromedriver")  # Use the correct path to your chromedriver
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        # Open Google
        driver.get("https://www.google.com")
        search_box = driver.find_element(By.NAME, "q")
        search_box.send_keys(query + Keys.RETURN)

        # Wait for page to load and display results
        time.sleep(3)

        # Extract the first result title
        first_result = driver.find_element(By.XPATH, "//h3")
        if first_result:
            return first_result.text
        else:
            return "No results found."

    except Exception as e:
        return f"Error occurred: {e}"

    finally:
        driver.quit()
def get_web_scraping_response(query):
    if can_be_answered_through_web_scraping(query):
        # Try using requests if it's static content
        response = web_scrap_general(query)
        if "No results" not in response:
            return response

        # If requests didn't work, fallback to Selenium
        response = google_search_selenium(query)
        return response
    else:
        return "This query can't be answered via web scraping."

def getfact(words, pos_tags, name):
    relationship_nouns = ["father", "mother", "son", "relative", "relatives", "friend", "friends"]
    noun_tags = ['NN', 'NNS', 'NNP', 'NNPS']

    current_relationship = next((word.lower() for word in words if word.lower() in relationship_nouns), None)
    final_relationship = ""
    entities = []

    # Ensure 'name' is a string or iterable
    if not isinstance(name, (str, list)):
        raise TypeError(f"'name' must be a string or list, but got {type(name)}")

    if current_relationship:
        if current_relationship in ["father", "mother"]:
            final_relationship = "son_of"
        elif current_relationship in ["friend", "friends"]:
            final_relationship = "are_friends"
        elif current_relationship in ["relative", "relatives"]:
            final_relationship = "are_relatives"
        elif current_relationship == "son":
            final_relationship = "son_of"

        if pos_tags[0][0] == "My" or pos_tags[0][0] == 'I' or (isinstance(name, str) and words[0] in name):
            entities.append(name)
            relevant_nouns = [word for word, tag in pos_tags if word not in relationship_nouns and tag in noun_tags]
            entities.append(relevant_nouns[1])
        else:
            relevant_nouns = [word for word, tag in pos_tags if word not in relationship_nouns and tag in noun_tags]
            entities = relevant_nouns[:2]
        if final_relationship == "son_of" and "my" not in words and "of" in words and words.index(current_relationship) + 1 < len(words):
            entities[0], entities[1] = entities[1], entities[0]

    if final_relationship and len(entities) > 0:
        if len(entities) == 1:
            entities.extend([name, entities[0]])
        relationship_string = f"{final_relationship}({entities[0]},{entities[1]})"
        entities.extend([final_relationship, relationship_string])
    print('Entities', entities)
    return entities



@app.route('/send_message', methods=['POST'])
def get_bot_response():
    message = request.json['message']
    find_root_node(message)
    response = getResponse(message)
    message = message.lower()
    message = remove_special_characters(message)
    sent_token = sent_tokenize(message)
    word_token = word_tokenize(message)
    name = database.get_name(userData.userEmail)
    gender = database.get_gender(userData.userEmail)
    curr_date = datetime.date.today()
    ip = database.get_ip(userData.userEmail)
    stop_words = set(stopwords.words('english'))
    tagged = pos_tag(word_token)
    k.setPredicate("fullname", name)
    k.setPredicate("name", name)
    k.setPredicate("email", userData.userEmail)
    k.setPredicate("gender", gender)

    if "Yes" in message or "yes" in message:
        if database.findRelation(userData.userEmail) in userData.last_message:
            name1 = database.findRelation(userData.userEmail)
            database.create_relation(name1,userData.userEmail)
    if "No" in message or "no" in message:
        print("Yes")
        if database.findRelation(userData.userEmail) in userData.last_message:

            database.update_norelation(userData.userEmail,database.findRelation(userData.userEmail))
    print('Word Token',word_token,'Tagged',tagged,'Name',name)  
    if getfact(word_token,tagged,name):
        print('Word Token',word_token,'Tagged',tagged,'Name',name)
        entities = getfact(word_token,tagged,name)
        database.create_social_network(entities[0],entities[1],entities[2])


    if can_be_answered_through_wordnet(word_token):
        last_word = can_be_answered_through_wordnet(word_token)
        synsets = wordnet.synsets(last_word)
        if synsets:
            response = f"{synsets[0].definition()}"
    elif can_be_answered_through_web_scraping(message):
        response = web_scrap_general(message)
    print(response)
    if "Recursion limit exceeded" in response or "None" in response or "Unknown" in response or "response" in response or "responses" in response or "responding" in response or not response:
        relation = database.findRelation(userData.userEmail)
        if relation:
            if relation in database.get_norelation(userData.userEmail):
                pass
            else:
                response = f"Do you know {relation} ? He lives near you."
                userData.last_message = response
        elif get_sentiment(database.get_episode_chat(userData.userEmail)) != "Neutral":
            sent = get_sentiment(database.get_episode_chat(userData.userEmail))
            response = f"You seems to be {sent} today. How is your day going?"
        print(get_sentiment(database.get_episode_chat(userData.userEmail)))
    comp_chat = "User: "+ message + "\n" + "Bot: " + response + "\n"
    database.update_episode(userData.userEmail,curr_date,comp_chat)
    return jsonify({'response': response, 'message': message})

if __name__ == "__main__":
    read_files()
    app.run(debug=True, port=8000)
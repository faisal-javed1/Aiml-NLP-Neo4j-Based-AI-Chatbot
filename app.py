import spacy
from nltk import Tree
from nltk.corpus import stopwords
import nltk
nltk.data.path.append(r'C:\Users\HP\nltk_data')  # or specify your desired directory
nltk.download('stopwords')
nltk.download('punkt_tab')
nlp = spacy.load("en_core_web_sm")

def tok_format(tok):
    return "_".join([tok.orth_, tok.tag_])

def to_nltk_tree(node):
    if node.n_lefts + node.n_rights > 0:
        return Tree(tok_format(node), [to_nltk_tree(child) for child in node.children])
    else:
        return tok_format(node)

def find_root_node(sentence):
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
                        print(left_entities, verbs, right_entities)
                        break

def get_referenced_name(pronoun_token):
    if pronoun_token.text.lower() in ["he", "she"]:
        for ancestor in pronoun_token.ancestors:
            if ancestor.ent_type_ in ["PERSON", "ORG"]:
                return ancestor.text
    return pronoun_token.text

sentence = u"Emma enjoys reading books. She often visits the library."

find_root_node(sentence)

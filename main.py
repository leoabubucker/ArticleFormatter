import docx2txt
import sys
import html
import re
import json
import sys
from pathlib import Path
import string
import os

class Article:
    articleAuthor = ""
    articleFileName = ""
    articleIssue = None
    articleTitle = ""
    articleShortTitle = ""
    articleNumber = 0
    articleImagePath = ""
    articleContentPath = ""
    articleCitationsPath = ""
    articlePreviewPath = ""
    def __init__(self, issue, title, shortTitle, author, number, imagePath, contentPath, citationsPath, previewPath):
        self.articleAuthor = author
        self.articleIssue = issue
        self.articleTitle = title
        self.articleNumber = number
        self.articleImagePath = imagePath
        self.articleContentPath = contentPath
        self.articleCitationsPath = citationsPath
        self.articlePreviewPath = previewPath
        self.articleShortTitle = shortTitle
        if self.articleTitle.count(" ") > 0:
    # Remove punctuation (like ':') before splitting
            cleanedTitle = self.articleTitle.lower().translate(str.maketrans('', '', string.punctuation))
            trimmedTitle = cleanedTitle.split()

    # Remove common stopwords
            for word in ['a', 'the', 'of']:
                while word in trimmedTitle:
                    trimmedTitle.remove(word)

            self.articleFileName = (trimmedTitle[0] + "-" + trimmedTitle[1]) + ".html"
        else:
            self.articleFileName = self.articleTitle + ".html"
        print("ARTICLE NAME-------------------------- " + self.articleFileName)
class Issue:
    issueFileName = ""
    issueTitle = ""
    issueNumber = 0
    issueDate = ""
    issueImagePath = ""
    issueArticles = []
    def __init__(self, title, number, date, path):
        self.issueTitle = title
        self.issueNumber = number
        self.issueDate = date
        self.issueImagePath = path
        self.issueFileName = "issue-" + str(self.issueNumber) + ".html"
        # if(self.issueTitle.count(" ") > 0):
        #     self.issueFileName = (self.issueTitle.split()[0] + "-" + self.issueTitle.split()[1]).lower() + ".html"
        # else:
        #     self.issueFileName = self.issueTitle + ".html"
    
    def addArticle(self, a):
        self.issueArticles.append(a)
     
def main():
    # Ensure a file path is provided
    if len(sys.argv) < 2:
        print("Usage: python script.py <path_to_json>")
        sys.exit(1)

    json_path = Path(sys.argv[1])

    # Check if the file exists
    if not json_path.is_file():
        print(f"Error: File not found - {json_path}")
        sys.exit(1)

    # Load JSON data
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    issue = data.get("issues", [{}])[0]  # Only one issue per file

    # Extract issue-level values
    issueInstance = Issue(issue.get("title"), issue.get("number"), issue.get("date"), issue.get("image_path"))

    # Iterate through each article
    for article in issue.get("articles", []):
        print(article.get("shortTitle"))
        articleInstance = Article(
            issueInstance,
            article.get("title"),
            article.get("shortTitle"),
            article.get("author"),
            article.get("number"),
            article.get("image_path"),
            article.get("content_path"),
            article.get("citations_path"),
            article.get("preview_path")
        )
        issueInstance.issueArticles.append(articleInstance)
    os.makedirs("output", exist_ok=True)
    os.makedirs("temp", exist_ok=True)
    createArticlePages(issueInstance)
    createIssuePage(issueInstance)
def createArticlePages(issue):

    for article in issue.issueArticles:
        templateFileText = ""
        contentFileText = ""
        citationsFileText = ""
        with open("./templates/articleTemplate.txt", 'r', encoding='utf-8') as templateFile:
            templateFileText = templateFile.read()
        with open(convertArticleDocx(article.articleContentPath), 'r', encoding='utf-8') as contentFile:
            contentFileText = contentFile.read()
            footnoteCount = contentFileText.count("<sup>")
            for i in range(1, footnoteCount + 1):
                contentFileText = contentFileText.replace("<sup>", f"<sup class='footnoteLink' id='fl{i}' onclick=\"goToElementWithHighlightModern('f{i}')\">", 1)

        if(article.articleCitationsPath != None):
            with open(convertCitationsDocx(article.articleCitationsPath), 'r', encoding='utf-8') as citationsFile:
                citationsFileText = citationsFile.read()
        
        with open("output/" + article.articleFileName, 'w', encoding='utf-8') as htmlFile:
                text = templateFileText
                text = text.replace("{---ARTICLE_TITLE---}", article.articleTitle)
                text = text.replace("{---ARTICLE_AUTHOR---}", article.articleAuthor)
                text = text.replace("{---ISSUE_DATE---}", issue.issueDate)
                text = text.replace("{---ARTICLE_IMAGE_PATH---}", article.articleImagePath)
                text = text.replace("{---ARTICLE_CONTENT---}", contentFileText)
                text = text.replace("{---ARTICLE_CITATIONS---}", "<div class='footnoteBorder'></div>" + citationsFileText)
                htmlFile.write(text)

def createIssuePage(issue):
    issueTemplateText = ""
    issueContentTemplateText = ""
    issuePreviewTemplateText = ""
    with open("./templates/issueTemplate.txt", 'r', encoding='utf-8') as templateFile:
        issueTemplateText = templateFile.read()
    with open("./templates/issueTemplateContentItem.txt", 'r', encoding='utf-8') as templateFile:
        issueContentTemplateText = templateFile.read()
    with open("./templates/issueTemplatePreviewItem.txt", 'r', encoding='utf-8') as templateFile:
            issuePreviewTemplateText = templateFile.read()
    with open("output/" + issue.issueFileName, 'w', encoding='utf-8') as issueHTML:
        allContentText = ""
        allPreviewText = ""
        issueText = issueTemplateText
        issueText = issueText.replace("{---ISSUE_TITLE---}", issue.issueTitle)
        issueText = issueText.replace("{---ISSUE_DATE---}", issue.issueDate)
        issueText = issueText.replace("{---ISSUE_NUMBER---}", issue.issueNumber)
        issueText = issueText.replace("{---ISSUE_IMAGE---}", issue.issueImagePath)
        for article in issue.issueArticles:
            contentText = issueContentTemplateText
            contentText = contentText.replace("{---ARTICLE_NUMBER---}", article.articleNumber)
            if(article.articleShortTitle != None):
                contentText = contentText.replace("{---ARTICLE_TITLE---}", article.articleShortTitle)
            else:
                contentText = contentText.replace("{---ARTICLE_TITLE---}", article.articleTitle)

            contentText = contentText.replace("{---ARTICLE_AUTHOR---}", article.articleAuthor)
            if(article != issue.issueArticles[len(issue.issueArticles) - 1]):
                contentText += "<br><br>"
            allContentText += contentText + "\n\n"

            previewText = issuePreviewTemplateText
            previewText = previewText.replace("{---ARTICLE_NUMBER---}", article.articleNumber)
            previewText = previewText.replace("{---ISSUE_NUMBER---}", issue.issueNumber)
            previewText = previewText.replace("{---ISSUE_IMAGE---}", article.articleImagePath)
            previewText = previewText.replace("{---ARTICLE_FILE_NAME---}", article.articleFileName)
            previewText = previewText.replace("{---ARTICLE_AUTHOR---}", article.articleAuthor)
            previewText = previewText.replace("{---ARTICLE_TITLE---}", article.articleTitle)
            previewContent = ""
            with open(convertPreviewDocx(article.articlePreviewPath), 'r', encoding='utf-8') as previewFile:
                previewContent = previewFile.read()
            previewText = previewText.replace("{---PREVIEW_CONTENT---}", previewContent)
            allPreviewText += previewText + "\n\n"
        issueText = issueText.replace("{---ISSUE_CONTENT_ITEMS---}", allContentText)
        issueText = issueText.replace("{---ISSUE_PREVIEW_ITEMS---}", allPreviewText)
        issueHTML.write(issueText)

        

def cleanText(text):
    # Unescape HTML entities (e.g., &ldquo;, &rsquo;)
    text = html.unescape(text)
    # Replace smart quotes and special characters with standard equivalents
    replacements = {
        '“': '"', '”': '"',
        '‘': "'", '’': "'",
        '–': '-', '—': '-',  # En dash and em dash
        '…': '...',
        '•': '*',
        '\u00a0': ' ',  # non-breaking space
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text

def convertArticleDocx(filePath):
    docName = filePath.split(".")[0]
    docName = docName.lower()
    print(docName)
    textPath = "temp/" + docName + ".txt"
    rawText = docx2txt.process(filePath)
    cleanedText = cleanText(rawText)
    with open(textPath, 'w', encoding='utf-8') as f:
        f.write(cleanedText)

    text = ""
    with open(textPath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
        for i, line in enumerate(lines):

            if(i % 2 != 0):
                text += "</p><p>"
            else:
                text += line
 
    textPath = "temp/" + docName +"_edit" + ".txt"
    with open(textPath, 'w', encoding='utf-8') as f:
        f.write(text)
    return textPath

def convertCitationsDocx(filePath):
    docName = filePath.split(".")[0]
    docName = docName.lower()
    print(docName)
    textPath = "temp/" + docName + ".txt"
    rawText = docx2txt.process(filePath)
    cleanedText = cleanText(rawText)
    with open(textPath, 'w', encoding='utf-8') as f:
        f.write(cleanedText)

    text = ""
    with open(textPath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        for _ in range(lines.count("\n")):
            lines.remove("\n")
        for i, line in enumerate(lines, 1):
            text += f"<p class='text footnote' id='f{i}' onclick=\"goToElementWithHighlightModern('fl{i}')\">" + line + "</p>"

    textPath = "temp/" + docName +"_edit" + ".txt"
    with open(textPath, 'w', encoding='utf-8') as f:
        f.write(text)
    return textPath

def convertPreviewDocx(filePath):
    docName = filePath.split(".")[0]
    docName = docName.lower()
    print(docName)
    textPath = "temp/" + docName + ".txt"
    rawText = docx2txt.process(filePath)
    cleanedText = cleanText(rawText)
    with open(textPath, 'w', encoding='utf-8') as f:
        f.write(cleanedText)      
    return textPath

if __name__ == "__main__":
    main()
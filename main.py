#!/usr/bin/env python import webapp2
from fastapi import FastAPI

#class MainHandler(webapp2.RequestHandler):
#    def get(self):
#        self.response.write('Hello world!')

#app = webapp2.WSGIApplication([ ('/', MainHandler) ], debug=True)

app = FastAPI()

@app.get("/")
def hello(name: str = "World"):
    """return a friendly HTTP greeting"""
    return {
        "message": f"hello {name}!"
    }
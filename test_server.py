import unittest,json
from bs4 import BeautifulSoup
import server
class Test(unittest.TestCase):
 def test_grouping(self):
  soup=BeautifulSoup('<div class="wprm-recipe-ingredient-group"><h4 class="wprm-recipe-group-name">Sauce</h4><li class="wprm-recipe-ingredient">1 1/2 cups cream</li></div>','html.parser')
  self.assertEqual(server.groups(soup,['1 1/2 cups cream'])[0]['section'],'Sauce')
 def test_schema(self):
  self.assertEqual(server.find_recipe({'@graph':[{'@type':'Recipe','name':'Test'}]})['name'],'Test')
if __name__=='__main__':unittest.main()

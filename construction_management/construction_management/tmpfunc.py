import json
import frappe
@frappe.whitelist()
def tempimport():
    strd = open("../../data.json", mode="r").read()
    data = json.loads(strd)
    return "just read " + str(len(strd)) + " chars"



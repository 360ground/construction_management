import json
import frappe


@frappe.whitelist()
def tempimport():
    strd = open("/home/frappe/frappe-bench/apps/construction_management/construction_management/construction_management/data.json",mode="r").read()
    data = json.loads(strd)
    return "just read " + str(len(strd)) + " chars"

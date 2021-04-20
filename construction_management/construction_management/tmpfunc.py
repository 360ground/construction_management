import json
import frappe


dependency = [
    "Unit",
    "Item",
    "Item Price",
    "Equipment Type",
    "Designation",
    "Activity Item",
    "Group Series",
    "Group",
    "Activities"
]


def insertdoc(type, datas):
    k = 0
    for data in datas:
        frappe.publish_realtime("progress", dict(progress=[k+1, len(datas)], title=("Creating "+type+" Records")), user=frappe.session.user)
        k += 1




@frappe.whitelist()
def tempimport():
    strd = open("/home/frappe/frappe-bench/apps/construction_management/construction_management/construction_management/data.json",mode="r").read()
    data = json.loads(strd)
    insertdoc("UOM",[{"uom_name":i} for i in data['units']])
    insertdoc("Item",data['items'])
    insertdoc("Item Price",data['itemps'])
    insertdoc("Equipment Type",data['eqtypes'])
    insertdoc("Designation",[{"designation_name":i} for i in data['desgs']])
    insertdoc("Activity Item",data['actitems'])
    insertdoc("Activity Series",[{"series":i} for i in data['series']])
    insertdoc("Activity Item Group",data['groups'])
    insertdoc("Activity Planning",data['acts'])
    return "just read " + str(len(strd)) + " chars"

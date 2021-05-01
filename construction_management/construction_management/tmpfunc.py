import json
import frappe
import time

import pymysql
from frappe.model.document import Document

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



def insertdoc(type, datas, ttprgress,ttlimportables):
    k = 0
    for data in datas:
        if (ttprgress+k) % 3 == 0:
            frappe.publish_realtime("progress", dict(progress=[ttprgress+k, ttlimportables], title="Importing...", description="Creating "+type+" (" + str(k) + " of " + str(len(datas))+" )"), user=frappe.session.user)
        doc: Document = frappe.new_doc(type)
        for i in data.keys():
            doc.set(i, data[i])
        try:
            doc.insert(ignore_if_duplicate=True, ignore_links=True)
        except frappe.DuplicateEntryError as ex:
            pass
        except pymysql.err.DataError as ex:
            raise Exception(type+" : "+json.dumps(data))
        k += 1

    return k



@frappe.whitelist()
def tempimport():
    strd = open("/home/frappe/frappe-bench/apps/construction_management/construction_management/construction_management/data.json",mode="r").read()
    data = json.loads(strd)

    #uoms = [{"uom_name":i} for i in data['units']]
    #items = data['items']
    #itemps = data['itemps']
    #eqtypes =data['eqtypes']
    #designs = [{"designation_name":i} for i in data['desgs']]
    #actitems = data['actitems']
    #series = [{"series":i} for i in data['series']]
    #grps =data['groups']
    acts = data['acts']
    ttlimportables =len(acts)  # len(uoms) + len(items) + len(itemps) + len(eqtypes) + len(designs) + len(actitems) + len(series) + len(grps) + len(acts)
    ttprgress=0
    frappe.publish_realtime("progress", dict(progress=[0, ttlimportables], title="Importing...", description="Initializing import"), user=frappe.session.user)
    #ttprgress += insertdoc("UOM",uoms, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Item",items, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Item Price",itemps, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Equipment Type",eqtypes, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Designation",designs, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Activity Item",actitems, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Activity Series",series, ttprgress, ttlimportables)
    #ttprgress += insertdoc("Activity Item Group",grps, ttprgress, ttlimportables)
    ttprgress += insertdoc("Activity Planning",acts, ttprgress, ttlimportables)
    frappe.db.commit()
    return "just read " + str(len(strd)) + " chars"

from __future__ import unicode_literals
import frappe
from frappe import _
from frappe.utils import flt,cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions
data = []
#def say_hello(doc, method):
    #print("\n\n+===============+\n\n")
    #print("in test\n\n")
    #print(doc.doctype,"\n")
    #print(doc.name,"\n")
    #check_for_subscription(doc, method)
    #print("+===============+\n\n")

def check_for_subscription(doc, method):
    doc_name=doc.doctype
    data=frappe.db.sql("""
        select  
        `tabSMS Alert`.`name`,
        `tabSMS Alert`.`owner`,
        `tabSMS Alert`.`message`,
        `tabSMS Alert`.`condition`,
        `tabSMS Alert`.`subject`,
        `tabSMS Alert`.`document_type`,
        `tabSMS Recipient`.`recipent_name`,
        `tabSMS Recipient`.`phone_number`
        from(`tabSMS Alert`
        inner join `tabSMS Recipient` ON `tabSMS Alert`.`name` = `tabSMS Recipient`.`parent`)
        where `tabSMS Alert`.`document_type` = %(doctype)s
    """
	  ,{"doctype":doc_name}, as_dict=1)
    print("============================")
    print("==== ",doc_name," =====")
    print("==== ",data," =====")
    print("============================")
    for r in data:
        print(r)

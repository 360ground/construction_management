# from __future__ import unicode_literals
# import frappe
# #from __future__ import print_function
# #from telesign.messaging import MessagingClient
# from frappe import _

# from frappe.core.doctype.sms_settings.sms_settings import send_sms
# from frappe.utils import flt,cstr
# from frappe.modules import scrub, get_module_path
# from frappe.utils import flt, cint, get_html_format
# from frappe.translate import send_translations
# import frappe.desk.reportview
# from frappe.permissions import get_role_permissions
# data = []
# customerid=""
# apikey=""
# messagetype="MKT"

# #def send_telesign_sms(recipents,message):
#     #for r in recipents:
#         #response=messaging.message(r,message,messagetype)
#         #print(response)


# class sms_tobesent:
#     name=""
#     message=""
#     recipents=[]
#     def __init__(self, name, message,recipent):
#         self.name = name
#         self.message = message
#         self.recipents.append(recipent)
#     def add_recipent(self,recipent):
#         self.recipents.append(recipent)
# mesage_quee=[]
# def check_for_subscription(doc, method):
#     doc_name=doc.doctype
#     data=frappe.db.sql("""
#         select  
#         `tabSMS Alert`.`name`,
#         `tabSMS Alert`.`owner`,
#         `tabSMS Alert`.`message`,
#         `tabSMS Alert`.`condition`,
#         `tabSMS Alert`.`subject`,
#         `tabSMS Alert`.`document_type`,
#         `tabSMS Recipient`.`recipent_name`,
#         `tabSMS Recipient`.`phone_number`
#         from(`tabSMS Alert`
#         inner join `tabSMS Recipient` ON `tabSMS Alert`.`name` = `tabSMS Recipient`.`parent`)
#         where `tabSMS Alert`.`document_type` = %(doctype)s
#     """
# 	  ,{"doctype":doc_name}, as_dict=1)
#     counter=0

#     for r in data:
#         if(frappe.safe_eval(r.condition, None, get_context(doc))):
#             if len(mesage_quee)==0:
#                 #print()
#                 tmpmsg=r.message
#                 try:
#                     tmpmsg=frappe.safe_eval(r.message, None, get_context(doc))
#                 except :
#                     tmpmsg=r.message
#                 sms_tmp=sms_tobesent(r.name,tmpmsg ,r.phone_number)
#                 mesage_quee.append(sms_tmp)
#                 del  sms_tmp

#             else:
#                 #print()
#                 for msgs in mesage_quee:
#                     if msgs.name == r.name:
#                         msgs.add_recipent(r.phone_number)
#                     else:
#                         tmpmsg=r.message
#                         try:
#                             tmpmsg=frappe.safe_eval(r.message, None, get_context(doc))
#                         except :
#                             tmpmsg=r.message
#                         sms_tmp=sms_tobesent(r.name,tmpmsg,r.phone_number)
#                         mesage_quee.append(sms_tmp)
#                         del  sms_tmp
#         #print("\n\n\nsize of quee ",len(mesage_quee)," counter ",counter," tot len ",len(data),"\n\n\n")
#         #frappe.msgprint("size of quee "+len(mesage_quee)+" counter "+counter, "Text Message Sent")
#         chk=counter+1
#         if (chk == len(data)) & (len(mesage_quee)>0) :
#             #print("\n\n\n IN Condition \n\n")
#             incount=0
#             #tempsms=send_msg_obj(mesage_quee)
#             #tempsms.send_now()
#             #del tempsms
#             for que in mesage_quee:
#                 send_sms(que.recipents, cstr(que.message))
#                 # print("\n\n###################\n\n")
#                 # print("no of recipents ",''.join(que.recipents)," message ",que.message)
#                 # print("\n\n###################\n\n")
#                 del que.recipents[0:(len(que.recipents))]
#                 #print("\n\n\nin for\n\n\n ",que.message)
#                 #frappe.msgprint("Message sent to "+" Message : ")

#             global mesage_quee
#             # print("\n\n###################\n\n")
#             # print("Size of MESSAGE QUEE BD ",len(mesage_quee))
#             # print("\n\n###################\n\n")
#             del mesage_quee[0:(len(mesage_quee))]
#             del data[0:(len(data))]
#             # print("\n\n###################\n\n")
#             # print("size of MESSAGE QUEE AD ",len(mesage_quee))
#             # print("\n\n###################\n\n")
#             #     #send_sms1(que.recipents,que.message)
#                 #send_telesign_sms(que.recipents,que.message)
#                 #send_sms(que.recipents, cstr(que.message))

#         counter=counter+1
#     counter=0

# # class send_msg_obj:
# #     tmp_msg_quee=[]
# #     def __init__(self, que):
# #         self.tmp_msg_quee = que
# #     def send_now(self):
# #         for que in self.tmp_msg_quee:
# #                 send_sms(que.recipents, cstr(que.message))
# #

# def get_context(doc):
# 	return {"doc": doc, "frappe.utils": frappe.utils}
# #def send_sms1(phone_number,message):
#     #frappe.msgprint("Message sent to "+''.join(phone_number)+" Message : \n"+message, "Text Message Sent")



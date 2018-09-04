# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import erpnext
from frappe import _
from frappe.utils import flt,cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions

def execute(filters=None):
	columns, data, data1, data2 = [], [],[],[]
	columns=get_columns()

	data  = frappe.db.sql("""
		SELECT name, contract_amount, project_variance, expenses, percent_completed
 From `tabConstruction Project` """)


#  	data2  = frappe.db.sql("""
# 		SELECT project_variance, expenses, percent_completed
#  From `tabConstruction Project`
#  WHERE 
# WEEK (modified) = WEEK( current_date ) - 1  AND YEAR( modified) = YEAR( current_date ); """)

	# col = ["Project", "Activity Planning", "Contract Amount","Actual Expense", "Expense Variance", 
	# "Estimated Income", "Actual Income", "Income Variance" ]

	# data = data1.append(data2)

	return columns, data


def get_columns():
	columns = [
		_("Project          ") + ":Link/Construction Project:150" , 
		_("Contract  ") + ":Currency" + ":150", 
		_("Todate Profit/Loss(ETB)       ") + ":Currency" + ":150", 
		_("Todate Expense (ETB)      ") + ":Currency" + ":150",
		_("Todate Profit/Loss Margin     ") + ":Currency" + ":150",

		# _("Previous Profit/Loss(ETB)       ") + ":Currency" + ":150", 
		# _("Previous Expense (ETB)      ") + ":Currency" + ":150",
		# _("Previous Profit/Loss Margin     ") + ":Currency" + ":150",
	]
	
	return columns



def add_total_row(columns, result):
	total_row = [""]*len(columns)
	for row in result:
		for i, col in enumerate(columns):
			if isinstance(row[i], long) or isinstance(row[i], float):
				total_row[i] = flt(total_row[i]) + flt(row[i])

	
	total_row[0] = "<b>Total"


	result.append(total_row)
	return result	
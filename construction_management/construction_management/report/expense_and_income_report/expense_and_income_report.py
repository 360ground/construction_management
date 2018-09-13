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
	columns, data = [], []
	columns=get_columns()

	data  = frappe.db.sql("""
		SELECT `tabActivity Planning`.project, `tabActivity Planning`.name, 
		ROUND(`tabActivity Planning`.`contract_amount`,2), ROUND(`tabActivity Planning`.`actual_price`,2) , ROUND(`tabActivity Planning`.`actual_price` * 12.5 ,2),
		ROUND(`tabActivity Planning`.variance, 2), ROUND(`tabActivity Planning`.estimated_income,2),
		ROUND(`tabActivity Planning`.actual_income,2), ROUND(`tabActivity Planning`.income_variance,2) FROM `tabActivity Planning`  
		WHERE 
			project = IFNULL(%(project)s, project LIKE '') 
		 AND
			name = IFNULL(%(name)s, name LIKE'')"""
		,{"project":filters.project, "name": filters.name}, as_list=1)

	col = ["Project", "Activity Planning", "Contract Amount","Actual Expense", "Expense Variance", 
	"Estimated Income", "Actual Income", "Income Variance" ]
	data = add_total_row(col, data)

	return columns, data


def get_columns():
	columns = [
		_("Project          ") + ":Link/Construction Project:150" , 
		_("Activity Planning       ") +  ":Link/Activity Planning:150" ,
		_("Contract Amount       ") + ":Currency" + ":150", 
		_("Actual Expense      ") + ":Currency" + ":150",
		_("Overhead Cost       ") + ":Currency" + ":150", 
		_("Expense Variance      ") + ":Currency" + ":150",
		_("Estimated Income     ") + ":Currency" + ":150",
		_("Actual Income        ") + ":Currency" + ":150",
		_("Income Variance         ") + ":Currency"+ ":150"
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
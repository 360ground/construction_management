# -*- coding: utf-8 -*-
# Copyright (c) 2017, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
import json


class ActivityPlanning(Document):
    pass



@frappe.whitelist()
def get_events(start, end, filters=None):
    """Returns events for Gantt / Calendar view rendering.

	:param start: Start date-time.
	:param end: End date-time.
	:param filters: Filters (JSON).
	"""
    from frappe.desk.calendar import get_event_conditions
    conditions = get_event_conditions("Activity Planning", filters)

    data = frappe.db.sql("""select name as `name`,
     start_date as `start_date`,
      end_date as `end_date`,
		activity_description as `activity_description`,
		 project as `project`,
		round((sum((SELECT `amount` FROM `tabActivity Entry`))/`contract_quantity`)*100,2) as `progress`,
		`dependencies` as `dependencies`
		  from `tabActivity Planning`
		where ((ifnull(start_date, '0000-00-00')!= '0000-00-00') \
				and (start_date <= %(end)s) \
			or ((ifnull(end_date, '0000-00-00')!= '0000-00-00') \
				and end_date >= %(start)s)
				)				
		{conditions}""".format(conditions=conditions), {
        "start": start,
        "end": end
    }, as_dict=True, update={"allDay": 0})

    return data

def get_plan_list(doctype, txt, filters, limit_start, limit_page_length=20):
    return frappe. db.sql('''select name as `name`,
     start_date as `start_date`,
      end_date as `end_date`,
		activity_description as `activity_description`,
		 project as `project`,
		round((sum((SELECT `amount` FROM `tabActivity Entry`))/`contract_quantity`)*100,2) as `progress`,
		`dependencies` as `dependencies`
		  from `tabActivity Planning`'''
                              , as_dict=True)


def get_list_context(context):
    raise Exception("Why aren't you working?")
    return {
        "show_sidebar": True,
        "show_search": True,
        'no_breadcrumbs': True,
        "title": "Fees",
        "get_list": get_plan_list
    }
# -*- coding: utf-8 -*-
# Copyright (c) 2017, Zoorya Technologies and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
import json


class ActivityPlanning(Document):
    pass


global tempimport


def tempimport():
    strd = open("./data.json", mode="r").read()
    data = json.loads(strd)
    return "just read " + str(len(strd)) + " chars"


@frappe.whitelist()
def get_events(start, end, filters=None):
    """Returns events for Gantt / Calendar view rendering.

	:param start: Start date-time.
	:param end: End date-time.
	:param filters: Filters (JSON).
	"""
    from frappe.desk.calendar import get_event_conditions
    conditions = get_event_conditions("Activity Planning", filters)

    data = frappe.db.sql("""select name, start_date, end_date,
		activity_description, project from `tabActivity Planning`
		where ((ifnull(start_date, '0000-00-00')!= '0000-00-00') \
				and (start_date <= %(end)s) \
			or ((ifnull(end_date, '0000-00-00')!= '0000-00-00') \
				and end_date >= %(start)s)
				)
	    and is_group != 1
				
		{conditions}""".format(conditions=conditions), {
        "start": start,
        "end": end
    }, as_dict=True, update={"allDay": 0})

    return data

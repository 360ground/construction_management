# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

import frappe
import os
import json

from frappe import _
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions
from itertools import groupby


def summedrows(title, indent, data, addata=None):
	if addata is None:
		addata = {}
	_sum = {"planning": title, "indent": indent, "is_group": True, "has_value": True, **addata}
	for row in data:
		for i in row.keys():
			if isinstance(row[i], int) or isinstance(row[i], float):
				_sum[i] = round(flt(_sum.get(i) or 0) + flt(row[i]), 2)

	return _sum


grp_indent = {}
grp_row = {}


def fetch_group_parents(group):
	pass


def parent_in_row(project, parent):
	return grp_row[project][parent] if (parent in grp_row[project].keys()) else False


def fetch_parent(group):
	the_pars = frappe.db.sql("""
    SELECT 
    `activity_group`
    FROM `tabActivity Item Group`
    WHERE `name`=%(grp)s
    """, {"grp": group}, as_list=1)
	return the_pars[0][0] if (len(the_pars) > 0) else None


def need_fetch(project, group):
	return group not in grp_row[project].keys()


def group_nester(prj, group, index):
	sols = []
	if need_fetch(prj, group):
		parents = []
		cp = group
		while True:
			cpar = fetch_parent(cp)
			parents.append(cp)
			if cpar is None:
				break
			cp = cpar
		parents = list(reversed(parents))  # grandparent -> parent -> child

		in_row = False
		for prnt in parents:
			_in_row = parent_in_row(prj, prnt)
			if _in_row:
				in_row = _in_row
		rnodes = parents[in_row:] if (in_row is not False) else parents
		rindex = in_row if (in_row is not False) else index
		__index = rindex
		for i, rnd in enumerate(rnodes):
			cpar = rnodes[i - 1] if (i > 0) else None
			if cpar is not None:
				sols.append((__index, grp_indent[prj][cpar] + 1, rnd))
				grp_indent[prj][rnd] = grp_indent[prj][cpar] + 1
				grp_row[prj][rnd] = __index
			else:
				sols.append((__index, 0, rnd))
				grp_indent[prj][rnd] = 0
				grp_row[prj][rnd] = __index
			__index += 1

	return sols


def postprocesstree(data: list):
	pdata = []
	ci = 0
	for key, grp in groupby(data, lambda x: x['project']):
		grp_row[key] = {}
		grp_indent[key] = {}
		group = [i for i in grp]
		pdata.append(
			summedrows("<a href='" + frappe.utils.get_url_to_form("Construction Project", key) + "'>" + key + "</a>",
					   ci, group))
		ci = 1
		for row in group:
			if (row.get("activity_group") != None):
				grp_tree = group_nester(key, row["activity_group"], len(pdata))
				for i, (at, ind, gname) in enumerate(grp_tree):
					pdata.insert(at, summedrows(
						"<a href='" + frappe.utils.get_url_to_form("Activity Item Group",
																   gname) + "'>" + gname + "</a>",
						ind + ci, [], {"is_a_group":True}))
		for row in group:
			row['indent'] = (ci + grp_indent[key][row["activity_group"]] + 1) if (
					row.get("activity_group") != None) else ci
			row['has_value'] = True
			pdata.insert(grp_row[key][row["activity_group"]] + 1, row) if (
					row.get("activity_group") != None) else pdata.append(
				row)

		ci = 0

	return pdata


def act_plan_item_to_link(data, col: list, i):
	virtualdata = []

	for b in range(len(data)):
		[plan, desc] = data[b][i].split("&&||")
		data[b][i] = "<a href='" + frappe.utils.get_url_to_form("Activity Planning", plan) + "'>" + desc + "</a>"
		virtualdict = {}
		for k in range(len(data[b])):
			virtualdict[col[k]['fieldname']] = data[b][k]
		virtualdata.append(virtualdict)

	return postprocesstree(virtualdata)


def execute(filters=None):
	project = "%%"
	start_date = ""
	end_date = ""

	if (filters.get("start_date")):
		start_date = filters.get("start_date")

	if (filters.get("end_date")):
		end_date = filters.get("end_date")

	if (filters.get("project")):
		project = filters.get("project")

	sql_dependency = """
WITH data_repo as (
    SELECT 
    `tabActivity Planning`.`project` as `project`,
    `tabDaily Entry`.`date`                                           as report_date,
    `tabActivity Planning`.`name`                                     as plan,
    `tabActivity Item`.`activity`                                     as act_item,
    `tabActivity Planning`.`start_date`                               as `pla_st`,
    `tabActivity Planning`.`end_date`                                 as `pla_en`,
    `tabActivity Planning`.`working_days`                             as `pla_dur`,
    `tabActivity Planning`.`activity_group` as `activity_group`,
           (SELECT `tabDaily Entry`.`date`
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE `tabActivity Entry`.`activity` = plan
            ORDER BY `tabDaily Entry`.`date` ASC
            LIMIT 1)                                                         as `act_st`,
           (SELECT `tabDaily Entry`.`date`
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE `tabActivity Entry`.`activity` = plan
            ORDER BY `tabDaily Entry`.`date` desc
            LIMIT 1)                                                         as `act_en`,
           (SELECT COUNT(DISTINCT `tabDaily Entry`.`date`)
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE `tabActivity Entry`.`activity` = plan)                     as `act_dur`,
           `tabActivity Item`.`unit`                                         as `act_unit`,
           `tabActivity Item`.`unit_rate`                                    as `act_rate`,
           `contract_amount`                                                 as `contract_amount`,
           `contract_quantity`                                               as `contract_quantity`,
           (SELECT SUM(`tabActivity Entry`.`amount`)
            FROM `tabActivity Entry`
            WHERE `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
              AND `tabActivity Entry`.`activity` = plan)                     as `today_amount`,
           (SELECT SUM(`tabActivity Entry`.`amount`)
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date,
                     `tabDaily Entry`.`date` BETWEEN (%(start_date)s) AND report_date)
              AND `tabActivity Entry`.`activity` = plan)                     as `total_done_amount`,
           (SELECT COUNT(*)
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date,
                     `tabDaily Entry`.`date` BETWEEN (%(start_date)s) AND report_date)
              AND `tabActivity Entry`.`activity` = plan)                     as `total_done_count`,
           (SELECT IFNULL((SELECT IFNULL(SUM((`tabHuman Resource Request`.`monthly_salary` * `tabHR Log Entry`.`qty`)),
                                         0) AS hr_cost
                           FROM `tabHR Log Entry`
                                    INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
                                    INNER JOIN `tabActivity Planning`
                                               ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
                                    INNER JOIN `tabHuman Resource Request`
                                               ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
                           WHERE `tabHR Log`.`date` = report_date
                             AND `tabHR Log`.`project` = IFNULL(%(project)s, `tabHR Log`.`project` LIKE '')
                             And `tabHuman Resource Request`.`project` =
                                 IFNULL(%(project)s, `tabHuman Resource Request`.`project` LIKE '')
                             AND `tabHuman Resource Request`.`project` = `tabDaily Entry`.`project`
                             AND `tabHR Log Entry`.`activity` = plan
                           GROUP BY `tabHuman Resource Request`.`project`
                          ), 0)) +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabEquipment Log Entry Planned`
                                              ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabEquipment Log Entry Planned`.`activity_planning` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabEquipment Log Entry Unplanned`
                                              ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabEquipment Log Entry Unplanned`.`activity` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabMachine Log Entry Unplanned`
                                              ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabMachine Log Entry Unplanned`.`activity` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabMachine Log Entry Planned`
                                              ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabMachine Log Entry Planned`.`activity_planning` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`),
                                         0) AS material_cost
                           FROM `tabMaterial Log Entry`
                                    INNER JOIN `tabMaterial Log`
                                               ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
                           WHERE `tabMaterial Log Entry`.`activity` = plan
                             AND `tabMaterial Log`.`date` = report_date
                             AND `tabMaterial Log Entry`.`activity` = plan), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`),
                                         0) AS fuel_cost
                           FROM `tabFuel Log Entry`
                                    INNER JOIN `tabMaterial Log`
                                               ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
                           WHERE `tabFuel Log Entry`.`activity` = plan
                             AND `tabMaterial Log`.`date` = report_date
                             AND `tabFuel Log Entry`.`activity` = plan), 0)) as total_expenses
    FROM `tabActivity Planning`
    WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` LIKE '',
             `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s)
      AND `tabDaily Entry`.`project` = IFNULL(%(project)s, `tabDaily Entry`.`project` LIKE '')
)
"""

	data = []
	if (filters.show_dates != 1):
		data = frappe.db.sql(sql_dependency + """
       SELECT 
       CONCAT(plan,"&&||",`act_item`) as "Link::100",

       report_date,

       `act_unit`,

       `act_rate`,

       `contract_amount`,

       `contract_quantity`,

       `today_amount`,

        CONCAT(ROUND((`today_amount`/`contract_quantity`)*100,2), %(per_char)s),

       total_done_amount/total_done_count,


       `contract_quantity` - `total_done_amount`,


       `act_rate` * `total_done_amount`,


       `total_expenses`,
       
       CONCAT(ROUND((`today_amount`/(total_done_amount/total_done_count))*100,2), %(per_char)s),
       (IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) > 95, '<b style="color:green">Healthy</b>',
                                         IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) BETWEEN 95 AND 80, '<b style="color:orange">At risk</b>',
                                            '<b style="color:red">Halted</b>'
       ))),
       `activity_group`,
       `project`
FROM data_repo

            """, {"start_date": filters.start_date, "end_date": filters.end_date, "project": filters.project,
				  "per_char": "%"}, as_list=1)
	else:
		data = frappe.db.sql(sql_dependency + """
       SELECT 
       CONCAT(plan,"&&||",`act_item`) as "Link::100",
       report_date,
       `pla_st`,
       `pla_en`,
       `pla_dur`,
       `act_st`,
       `act_en`,
       `act_dur`,
       `act_unit`,

       `act_rate`,

       `contract_amount`,

       `contract_quantity`,

       `today_amount`,
    
       CONCAT(ROUND((`today_amount`/`contract_quantity`)*100,2), %(per_char)s),

       total_done_amount/total_done_count,


       `contract_quantity` - `total_done_amount`,


       `act_rate` * `total_done_amount`,


       `total_expenses`,
       CONCAT(ROUND((`today_amount`/(total_done_amount/total_done_count))*100,2), %(per_char)s),
       (IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) > 95, '<b style="color:green">Healthy</b>',
                                         IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) BETWEEN 95 AND 80, '<b style="color:orange">At risk</b>',
                                            '<b style="color:red">Halted</b>'
                                             ))),
       
       
      `activity_group`,
      `project`

FROM data_repo

            """, {"start_date": filters.start_date, "end_date": filters.end_date, "project": filters.project,
				  "per_char": "%"}, as_list=1)

	col = get_columns_withdates() if (
			filters.show_dates == 1) else get_columns()  # ["Date", "Planning", "Activity", "Unit", "Rate", "Planned Amount", "Planned Qty",
	data = act_plan_item_to_link(data, col, 0)

	# "Executed Qty", "Daily Load Avg", "Remaining Qty", "Income", "Expense"]
	data = add_total_row(col, data)
	return col, data

	# else:
	# 	data = []
	# 	data = frappe.db.sql("""
	# 		SELECT `tabDaily Entry`.`project` as project , `tabDaily Entry`.`date` as report_date, `tabActivity Planning`.`name` as plan ,
	# 			SUM(`contract_amount`*
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan)  /
	# 			`contract_quantity`),
	# 			SUM((SELECT IFNULL(SUM(
	# 			CASE
	# 				WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN
	# 					(`tabHuman Resource Request`.`monthly_salary`/30) * `tabHR Log Entry`.`qty`
	# 				ELSE
	# 					`tabHuman Resource Request`.`daily_payment` * `tabHR Log Entry`.`qty`
	# 			END), 0) AS hr_cost
	# 			FROM `tabHR Log Entry`
	# 			INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
	# 			INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
	# 			WHERE `tabHR Log`.`date` = report_date AND `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '')+
	# 			(SELECT IFNULL(SUM(
	# 				CASE
	# 			    	WHEN `tabEquipment Profile`.`owner` = "Beaka" THEN
	# 			    		(`tabEquipment Cost Entry`.`total_cost_hr` * HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabEquipment Cost Entry`.`std_fuel_consumption`)+
	# 			    		(`tabEquipment Cost Entry`.`overhead_cost` * HOUR(TIMEDIFF(`end_time`, `start_time`)))
	# 			    	ELSE
	# 			    		((`tabSupplier Quotation Table`.`total_cost_hr`-
	# 			    		(`tabSupplier Quotation Table`.`total_cost_hr`*`tabSupplier Quotation Table`.`discount`/100))*
	# 			    		HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabSupplier Quotation Table`.`std_fuel_consumption`)
	# 				END) , 0) AS equipment_cost
	# 			FROM `tabEquipment Log`
	# 			LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
	# 			LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
	# 			LEFT JOIN `tabSupplier Quotation Table` ON `tabSupplier Quotation Table`.`equipment` = `tabEquipment Profile`.`name`
	# 			LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
	# 			WHERE `tabEquipment Cost Entry`.`date` = (SELECT `date` FROM `tabEquipment Cost Entry` WHERE `date`<= report_date ORDER BY `date` DESC LIMIT 1)
	# 			AND `tabEquipment Log Entry Planned`.`activity_planning` = plan AND `tabEquipment Log`.`report_date` = report_date
	# 			))+
	#
	# 			(SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabItem`.`standard_rate`), 0) AS material_cost
	# 			FROM `tabMaterial Log Entry`
	# 			INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
	# 			INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Log Entry`.`item`
	# 			WHERE `tabMaterial Log Entry`.`activity` = plan AND `tabMaterial Log`.`date` = report_date AND `tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE '')))
	# 		FROM `tabDaily Entry`
	# 		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 		WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date`  LIKE '', `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 		GROUP BY project
	# 		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project}, as_list=1)
	#
	#
	#
	# 	# col = ["Project",  "Date", "Activity", "Income", "Expense"]
	# 	col = get_columns()
	# 	data = add_total_row(col, data)
	# 	return col, data;


def get_columns_withdates():
	columns = [
		{
			"fieldname": "planning",
			"fieldtype": "HTML",
			"label": _("Planning"),
			"width": 300
		},
		{
			"fieldname": "date",
			"fieldtype": "Date",
			"label": _("Report Date"),
			"width": 150
		},
		{
			"fieldname": "pla_st",
			"fieldtype": "Date",
			"label": _("Planned Start Date"),
			"width": 200
		},
		{
			"fieldname": "pla_en",
			"fieldtype": "Date",
			"label": _("Planned End Date"),
			"width": 200
		},
		{
			"fieldname": "pla_dur",
			"fieldtype": "Float",
			"label": _("Planned Duration (Days)"),
			"width": 250
		},
		{
			"fieldname": "act_st",
			"fieldtype": "Date",
			"label": _("Actual Start Date"),
			"width": 200
		},
		{
			"fieldname": "act_en",
			"fieldtype": "Date",
			"label": _("Actual End Date"),
			"width": 200
		},
		{
			"fieldname": "act_dur",
			"fieldtype": "Float",
			"label": _("Actual Duration (Days)"),
			"width": 250
		},
		{
			"fieldname": "unit",
			"fieldtype": "Data",
			"label": _("Unit"),
			"width": 150
		},
		{
			"fieldname": "rate",
			"fieldtype": "Currency",
			"label": _("Rate"),
			"width": 150
		},
		{
			"fieldname": "pla_amt",
			"fieldtype": "Currency",
			"label": _("Planned Amount "),
			"width": 150
		},
		{
			"fieldname": "pla_qty",
			"fieldtype": "Float",
			"label": _("Planned Qty "),
			"width": 150
		},
		{
			"fieldname": "exe_qty",
			"fieldtype": "Float",
			"label": _("Executed Qty "),
			"width": 150
		},
		{
			"fieldname": "exe_per",
			"fieldtype": "Data",
			"label": _("Executed % "),
			"width": 150
		},
		{
			"fieldname": "daily_avg",
			"fieldtype": "Data",
			"label": _("Daily Load Avg"),
			"width": 150
		},
		{
			"fieldname": "rem_qty",
			"fieldtype": "Float",
			"label": _("Remaining Qty "),
			"width": 150
		},
		{
			"fieldname": "income",
			"fieldtype": "Currency",
			"label": _("Income "),
			"width": 150
		},
		{
			"fieldname": "expense",
			"fieldtype": "Currency",
			"label": _("Expense "),
			"width": 150
		},
		{
			"fieldname": "eff_per",
			"fieldtype": "Data",
			"label": _("Efficiency % "),
			"width": 150
		},
		{
			"fieldname": "health_check",
			"fieldtype": "HTML",
			"label": _("Status "),
			"width": 150
		},
		{
			"fieldname": "activity_group",
			"fieldtype": "Link",
			"label": _("Parent"),
			"options": "Activity Item Group",
			# "hidden": 1,
			# "print_hide": 1
		},
		{
			"fieldname": "project",
			"fieldtype": "Link",
			"label": _("Parent"),
			"options": "Construction Project",
			# "hidden": 1,
			# "print_hide": 1
		}
	]
	return columns


def get_columns():
	columns = [
		{
			"fieldname": "planning",
			"fieldtype": "HTML",
			"label": _("Planning"),
			"width": 300
		},
		{
			"fieldname": "date",
			"fieldtype": "Date",
			"label": _("Report Date"),
			"width": 150
		},
		{
			"fieldname": "unit",
			"fieldtype": "Data",
			"label": _("Unit"),
			"width": 150
		},
		{
			"fieldname": "rate",
			"fieldtype": "Currency",
			"label": _("Rate"),
			"width": 150
		},
		{
			"fieldname": "pla_amt",
			"fieldtype": "Currency",
			"label": _("Planned Amount "),
			"width": 150
		},
		{
			"fieldname": "pla_qty",
			"fieldtype": "Float",
			"label": _("Planned Qty "),
			"width": 150
		},
		{
			"fieldname": "exe_qty",
			"fieldtype": "Float",
			"label": _("Executed Qty "),
			"width": 150
		},
		{
			"fieldname": "exe_per",
			"fieldtype": "Data",
			"label": _("Executed % "),
			"width": 150
		},
		{
			"fieldname": "daily_avg",
			"fieldtype": "Data",
			"label": _("Daily Load Avg"),
			"width": 150
		},
		{
			"fieldname": "rem_qty",
			"fieldtype": "Float",
			"label": _("Remaining Qty "),
			"width": 150
		},
		{
			"fieldname": "income",
			"fieldtype": "Currency",
			"label": _("Income "),
			"width": 150
		},
		{
			"fieldname": "expense",
			"fieldtype": "Currency",
			"label": _("Expense "),
			"width": 150
		},
		{
			"fieldname": "eff_per",
			"fieldtype": "Data",
			"label": _("Efficiency % "),
			"width": 150
		},
		{
			"fieldname": "health_check",
			"fieldtype": "HTML",
			"label": _("Status "),
			"width": 150
		},
		{
			"fieldname": "activity_group",
			"fieldtype": "Link",
			"label": _("Parent"),
			"options": "Activity Item Group",
			# "hidden": 1,
			# "print_hide": 1
		},
		{
			"fieldname": "project",
			"fieldtype": "Link",
			"label": _("Parent"),
			"options": "Construction Project",
			# "hidden": 1,
			# "print_hide": 1
		}
	]
	return columns


def add_total_row(columns, result):
	total_row = [""] * len(columns)
	for row in result:
		if (row.get('is_group') or False):
			continue
		for i, col in enumerate(columns):
			if isinstance(row[col['fieldname']], int) or isinstance(row[col['fieldname']], float):
				total_row[i] = round(flt(total_row[i]) + flt(row[col['fieldname']]), 2)

	total_row[0] = "<b>Total</b>"
	if len(result) > 0:
		result.append([""] * len(columns))
		result.append(total_row)
	return result

	# Documentation
	# This report is vast and include multiple tables
	# Here we describe how to get each column and what are those columns mean
	#
	#
	#	1, Date - is the report date (The date selected when daily entry inserted)
	#			- Table ==>	`tabDaily Entry` (Daily Entry)
	#			- Calculation ==>	no calculation
	#
	#	2, Planning - is the name in Activity Planning. It is automatically generated in the sysytem.
	#				- Table ==>	`tabActivity Planning` (Activity Planning)
	#				- Calculation ==>	no calculation
	#
	#	3, Activity - is the name of activity given when the activity entered. It is referenced in Activity Planning
	#				- Table ==> `tabActivity Item` (Activity Item)
	#				- Calculation ==> no calculation
	#
	#	4, Unit - is the unit given when the Activity Item inserted
	#			- Table ==> `tabActivity Item` (Activity Item)
	#			- Calculation ==> no calculation
	#
	#	5, Rate - is the unit rate given when the Activity Item inserted
	#			- Table ==> `tabActivity Item` (Activity Item)
	#			- Calculation ==> no calculation
	#
	#	6, Contract Amt - is the Birr amount of the planned acticity. It is automatically calculated by multiplying unit rate and contract qty
	#					- Table ==>	`tabActivity Planning` (Activity Planning)
	#					- Calculation ==> (unit_rate * contract_qty) ... but its is calculated when the form is submitted.
	#
	#	7, Contact Qty 	- is the qty work to be done base on the unit given
	#					- Table ==>	`tabActivity Planning` (Activity Planning)
	#					- Calculation ==> no calculation
	#
	#	8, Planned Amt 	- is the the expected work done upto the report day based on daily_load (including repor date)
	#					- Table ==> `tabDaily Entry` (to get how many days worked upto report date) and `tabActivity Planning` (to get daily load)
	#					- Calculation ==> Number of reports or daily entries upto report date * daily load
	#
	#	9, Done Qty - is the qty enetered when the Daily Entry is submitted
	#				- Table ==> `tabDaily Entry`
	#				- Calculation ==> no calculation
	#
	#	10, Daily Load Avg 	- is calculated to find the average done qty based on the report date
	#						- Table ==> `tabDaily Entry` (Daily Entry)
	#						- Calculation ==> The sum of done qty / the count of reports (Daily entry) or worked days
	#
	#
	#	11, Daily Load 	- is the avarage qty of contract qty for working days
	#					- Table ==> `tabActivity Planning` (Activity Planning)
	#					- Calculation ==> (contract_qty / working_days) ... but its is calculated when the form is submitted.
	#
	#
	#	12, Remaining Qty 	- is the remaining qty of work
	#						- Table ==> `tabDaily Entry` ()
	#						- Calculation ==> contract qty - sum of done qty unto the report date
	#
	#
	#	13, Income -
	#
	#
	#
	#
	#

	# Prev sql > b4 comme

	# SELECT `tabDaily Entry`.`date` as report_date,
	# 		`tabActivity Planning`.`name` as plan,
	# 		`tabActivity Item`.`activity`,
	# 		`tabActivity Item`.`unit`,
	# 		`tabActivity Item`.`unit_rate`,
	# 		`contract_amount`,
	# 		`contract_quantity`,
	# 			((SELECT COUNT(*)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date)  AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) * `daily_load`),
	# 			`tabActivity Entry`.`amount`,
	#
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) /
	# 			(SELECT COUNT(*)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) ,
	#
	# 			`daily_load`,
	#
	# 			`contract_quantity`-
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan),
	#
	# 			`contract_amount`*
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) /
	# 			`contract_quantity`,
	#
	#
	#
	# 			(SELECT IFNULL(SUM(
	# 			CASE
	# 				WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN
	# 					(`tabHuman Resource Request`.`monthly_salary`/30) * `tabHR Log Entry`.`qty`
	# 				ELSE
	# 					`tabHuman Resource Request`.`daily_payment` * `tabHR Log Entry`.`qty`
	# 			END), 0) AS hr_cost
	# 			FROM `tabHR Log Entry`
	# 			INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
	# 			INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
	# 			WHERE `tabHR Log`.`date` = report_date AND `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '') +
	#
	# 			(SELECT IFNULL(SUM(
	# 				CASE
	# 			    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN
	# 			    		(`tabEquipment Cost Entry`.`total_cost_hr` * HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabEquipment Cost Entry`.`std_fuel_consumption`)+
	# 			    		(`tabEquipment Cost Entry`.`overhead_cost` * HOUR(TIMEDIFF(`end_time`, `start_time`)))
	# 			    	ELSE
	# 			    		((`tabSupplier Quotation Table`.`total_cost_hr`-
	# 			    		(`tabSupplier Quotation Table`.`total_cost_hr`*`tabSupplier Quotation Table`.`discount`/100))*
	# 			    		HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabSupplier Quotation Table`.`std_fuel_consumption`)
	# 				END) , 0) AS equipment_cost
	# 			FROM `tabEquipment Log`
	# 			LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
	# 			LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
	# 			LEFT JOIN `tabSupplier Quotation Table` ON `tabSupplier Quotation Table`.`equipment` = `tabEquipment Profile`.`name`
	# 			LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
	# 			WHERE `tabEquipment Cost Entry`.`date` = (SELECT `date` FROM `tabEquipment Cost Entry` WHERE `date`<= report_date ORDER BY `date` DESC LIMIT 1)
	# 			AND `tabEquipment Log Entry Planned`.`activity_planning` = plan AND `tabEquipment Log`.`report_date` = report_date)) +
	#
	# 			(SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabItem`.`standard_rate`), 0) AS material_cost
	# 			FROM `tabMaterial Log Entry`
	# 			INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
	# 			INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Log Entry`.`item`
	# 			WHERE `tabMaterial Log Entry`.`activity` = plan AND `tabMaterial Log`.`date` = report_date AND `tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE ''))
	#
	# 		FROM `tabDaily Entry`
	# 		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 		WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date`  LIKE '', `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	#
# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt

import frappe
import os
import json

from frappe import _
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions
from itertools import groupby


def summedrows(title, indent, data, addata=None):
	if addata is None:
		addata = {}
	_sum = {"planning": title, "indent": indent, "is_group": True, "has_value": True, **addata}
	for row in data:
		for i in row.keys():
			if isinstance(row[i], int) or isinstance(row[i], float):
				_sum[i] = round(flt(_sum.get(i) or 0) + flt(row[i]), 2)

	return _sum


grp_indent = {}
grp_row = {}


def fetch_group_parents(group):
	pass


def parent_in_row(project, parent):
	return grp_row[project][parent] if (parent in grp_row[project].keys()) else False


def fetch_parent(group):
	the_pars = frappe.db.sql("""
    SELECT 
    `activity_group`
    FROM `tabActivity Item Group`
    WHERE `name`=%(grp)s
    """, {"grp": group}, as_list=1)
	return the_pars[0][0] if (len(the_pars) > 0) else None


def need_fetch(project, group):
	return group not in grp_row[project].keys()


def group_nester(prj, group, index):
	sols = []
	if need_fetch(prj, group):
		parents = []
		cp = group
		while True:
			cpar = fetch_parent(cp)
			parents.append(cp)
			if cpar is None:
				break
			cp = cpar
		parents = list(reversed(parents))  # grandparent -> parent -> child

		in_row = False
		for prnt in parents:
			_in_row = parent_in_row(prj, prnt)
			if _in_row:
				in_row = _in_row
		rnodes = parents[in_row:] if (in_row is not False) else parents
		rindex = in_row if (in_row is not False) else index
		__index = rindex
		for i, rnd in enumerate(rnodes):
			cpar = rnodes[i - 1] if (i > 0) else None
			if cpar is not None:
				sols.append((__index, grp_indent[prj][cpar] + 1, rnd))
				grp_indent[prj][rnd] = grp_indent[prj][cpar] + 1
				grp_row[prj][rnd] = __index
			else:
				sols.append((__index, 0, rnd))
				grp_indent[prj][rnd] = 0
				grp_row[prj][rnd] = __index
			__index += 1

	return sols


def postprocesstree(data: list):
	pdata = []
	ci = 0
	for key, grp in groupby(data, lambda x: x['project']):
		grp_row[key] = {}
		grp_indent[key] = {}
		group = [i for i in grp]
		pdata.append(
			summedrows("<a href='" + frappe.utils.get_url_to_form("Construction Project", key) + "'>" + key + "</a>",
					   ci, group))
		ci = 1
		for row in group:
			if (row.get("activity_group") != None):
				grp_tree = group_nester(key, row["activity_group"], len(pdata))
				for i, (at, ind, gname) in enumerate(grp_tree):
					pdata.insert(at, summedrows(
						"<a href='" + frappe.utils.get_url_to_form("Activity Item Group",
																   gname) + "'>" + gname + "</a>",
						ind + ci, [], {"is_a_group":True}))
		for row in group:
			row['indent'] = (ci + grp_indent[key][row["activity_group"]] + 1) if (
					row.get("activity_group") != None) else ci
			row['has_value'] = True
			pdata.insert(grp_row[key][row["activity_group"]] + 1, row) if (
					row.get("activity_group") != None) else pdata.append(
				row)

		ci = 0

	return pdata


def act_plan_item_to_link(data, col: list, i):
	virtualdata = []

	for b in range(len(data)):
		[plan, desc] = data[b][i].split("&&||")
		data[b][i] = "<a href='" + frappe.utils.get_url_to_form("Activity Planning", plan) + "'>" + desc + "</a>"
		virtualdict = {}
		for k in range(len(data[b])):
			virtualdict[col[k]['fieldname']] = data[b][k]
		virtualdata.append(virtualdict)

	return postprocesstree(virtualdata)


def execute(filters=None):
	project = "%%"
	start_date = ""
	end_date = ""

	if (filters.get("start_date")):
		start_date = filters.get("start_date")

	if (filters.get("end_date")):
		end_date = filters.get("end_date")

	if (filters.get("project")):
		project = filters.get("project")

	sql_dependency = """
WITH data_repo as (
    SELECT 
    `tabActivity Planning`.`project` as `project`,
    `tabDaily Entry`.`date`                                           as report_date,
    `tabActivity Planning`.`name`                                     as plan,
    `tabActivity Item`.`activity`                                     as act_item,
    `tabActivity Planning`.`start_date`                               as `pla_st`,
    `tabActivity Planning`.`end_date`                                 as `pla_en`,
    `tabActivity Planning`.`working_days`                             as `pla_dur`,
    `tabActivity Planning`.`activity_group` as `activity_group`,
           (SELECT `tabDaily Entry`.`date`
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE `tabActivity Entry`.`activity` = plan
            ORDER BY `tabDaily Entry`.`date` ASC
            LIMIT 1)                                                         as `act_st`,
           (SELECT `tabDaily Entry`.`date`
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE `tabActivity Entry`.`activity` = plan
            ORDER BY `tabDaily Entry`.`date` desc
            LIMIT 1)                                                         as `act_en`,
           (SELECT COUNT(DISTINCT `tabDaily Entry`.`date`)
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE `tabActivity Entry`.`activity` = plan)                     as `act_dur`,
           `tabActivity Item`.`unit`                                         as `act_unit`,
           `tabActivity Item`.`unit_rate`                                    as `act_rate`,
           `contract_amount`                                                 as `contract_amount`,
           `contract_quantity`                                               as `contract_quantity`,
           (SELECT SUM(`tabActivity Entry`.`amount`)
            FROM `tabActivity Entry`
            WHERE `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
              AND `tabActivity Entry`.`activity` = plan)                     as `today_amount`,
           (SELECT SUM(`tabActivity Entry`.`amount`)
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date,
                     `tabDaily Entry`.`date` BETWEEN (%(start_date)s) AND report_date)
              AND `tabActivity Entry`.`activity` = plan)                     as `total_done_amount`,
           (SELECT COUNT(*)
            FROM `tabActivity Entry`
                     INNER JOIN `tabDaily Entry` ON `tabDaily Entry`.`name` = `tabActivity Entry`.`parent`
            WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date,
                     `tabDaily Entry`.`date` BETWEEN (%(start_date)s) AND report_date)
              AND `tabActivity Entry`.`activity` = plan)                     as `total_done_count`,
           (SELECT IFNULL((SELECT IFNULL(SUM((`tabHuman Resource Request`.`monthly_salary` * `tabHR Log Entry`.`qty`)),
                                         0) AS hr_cost
                           FROM `tabHR Log Entry`
                                    INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
                                    INNER JOIN `tabActivity Planning`
                                               ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
                                    INNER JOIN `tabHuman Resource Request`
                                               ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
                           WHERE `tabHR Log`.`date` = report_date
                             AND `tabHR Log`.`project` = IFNULL(%(project)s, `tabHR Log`.`project` LIKE '')
                             And `tabHuman Resource Request`.`project` =
                                 IFNULL(%(project)s, `tabHuman Resource Request`.`project` LIKE '')
                             AND `tabHuman Resource Request`.`project` = `tabDaily Entry`.`project`
                             AND `tabHR Log Entry`.`activity` = plan
                           GROUP BY `tabHuman Resource Request`.`project`
                          ), 0)) +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabEquipment Log Entry Planned`
                                              ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabEquipment Log Entry Planned`.`activity_planning` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabEquipment Log Entry Unplanned`
                                              ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabEquipment Log Entry Unplanned`.`activity` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabMachine Log Entry Unplanned`
                                              ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabMachine Log Entry Unplanned`.`activity` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`cost`), 0) AS equipment_cost
                           FROM `tabEquipment Log`
                                    LEFT JOIN `tabEquipment Profile`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
                                    LEFT JOIN `tabEquipment Cost Entry`
                                              ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
                                    LEFT JOIN `tabMachine Log Entry Planned`
                                              ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
                           WHERE `tabMachine Log Entry Planned`.`activity_planning` = plan
                             AND `tabEquipment Log`.`report_date` = report_date), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`),
                                         0) AS material_cost
                           FROM `tabMaterial Log Entry`
                                    INNER JOIN `tabMaterial Log`
                                               ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
                           WHERE `tabMaterial Log Entry`.`activity` = plan
                             AND `tabMaterial Log`.`date` = report_date
                             AND `tabMaterial Log Entry`.`activity` = plan), 0))
               +
           (SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`),
                                         0) AS fuel_cost
                           FROM `tabFuel Log Entry`
                                    INNER JOIN `tabMaterial Log`
                                               ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
                           WHERE `tabFuel Log Entry`.`activity` = plan
                             AND `tabMaterial Log`.`date` = report_date
                             AND `tabFuel Log Entry`.`activity` = plan), 0)) as total_expenses
    FROM `tabDaily Entry`
             INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
             INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
             INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
    WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` LIKE '',
             `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s)
      AND `tabDaily Entry`.`project` = IFNULL(%(project)s, `tabDaily Entry`.`project` LIKE '')
)
"""

	data = []
	if (filters.show_dates != 1):
		data = frappe.db.sql(sql_dependency + """
       SELECT 
       CONCAT(plan,"&&||",`act_item`) as "Link::100",

       report_date,

       `act_unit`,

       `act_rate`,

       `contract_amount`,

       `contract_quantity`,

       `today_amount`,

        CONCAT(ROUND((`today_amount`/`contract_quantity`)*100,2), %(per_char)s),

       total_done_amount/total_done_count,


       `contract_quantity` - `total_done_amount`,


       `act_rate` * `total_done_amount`,


       `total_expenses`,
       
       CONCAT(ROUND((`today_amount`/(total_done_amount/total_done_count))*100,2), %(per_char)s),
       (IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) > 95, '<b style="color:green">Healthy</b>',
                                         IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) BETWEEN 95 AND 80, '<b style="color:orange">At risk</b>',
                                            '<b style="color:red">Halted</b>'
       ))),
       `activity_group`,
       `project`
FROM data_repo

            """, {"start_date": filters.start_date, "end_date": filters.end_date, "project": filters.project,
				  "per_char": "%"}, as_list=1)
	else:
		data = frappe.db.sql(sql_dependency + """
       SELECT 
       CONCAT(plan,"&&||",`act_item`) as "Link::100",
       report_date,
       `pla_st`,
       `pla_en`,
       `pla_dur`,
       `act_st`,
       `act_en`,
       `act_dur`,
       `act_unit`,

       `act_rate`,

       `contract_amount`,

       `contract_quantity`,

       `today_amount`,
    
       CONCAT(ROUND((`today_amount`/`contract_quantity`)*100,2), %(per_char)s),

       total_done_amount/total_done_count,


       `contract_quantity` - `total_done_amount`,


       `act_rate` * `total_done_amount`,


       `total_expenses`,
       CONCAT(ROUND((`today_amount`/(total_done_amount/total_done_count))*100,2), %(per_char)s),
       (IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) > 95, '<b style="color:green">Healthy</b>',
                                         IF(((DATEDIFF(current_date, act_en) / pla_dur) * 100) BETWEEN 95 AND 80, '<b style="color:orange">At risk</b>',
                                            '<b style="color:red">Halted</b>'
                                             ))),
       
       
      `activity_group`,
      `project`

FROM data_repo

            """, {"start_date": filters.start_date, "end_date": filters.end_date, "project": filters.project,
				  "per_char": "%"}, as_list=1)

	col = get_columns_withdates() if (
			filters.show_dates == 1) else get_columns()  # ["Date", "Planning", "Activity", "Unit", "Rate", "Planned Amount", "Planned Qty",
	data = act_plan_item_to_link(data, col, 0)

	# "Executed Qty", "Daily Load Avg", "Remaining Qty", "Income", "Expense"]
	data = add_total_row(col, data)
	return col, data

	# else:
	# 	data = []
	# 	data = frappe.db.sql("""
	# 		SELECT `tabDaily Entry`.`project` as project , `tabDaily Entry`.`date` as report_date, `tabActivity Planning`.`name` as plan ,
	# 			SUM(`contract_amount`*
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan)  /
	# 			`contract_quantity`),
	# 			SUM((SELECT IFNULL(SUM(
	# 			CASE
	# 				WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN
	# 					(`tabHuman Resource Request`.`monthly_salary`/30) * `tabHR Log Entry`.`qty`
	# 				ELSE
	# 					`tabHuman Resource Request`.`daily_payment` * `tabHR Log Entry`.`qty`
	# 			END), 0) AS hr_cost
	# 			FROM `tabHR Log Entry`
	# 			INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
	# 			INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
	# 			WHERE `tabHR Log`.`date` = report_date AND `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '')+
	# 			(SELECT IFNULL(SUM(
	# 				CASE
	# 			    	WHEN `tabEquipment Profile`.`owner` = "Beaka" THEN
	# 			    		(`tabEquipment Cost Entry`.`total_cost_hr` * HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabEquipment Cost Entry`.`std_fuel_consumption`)+
	# 			    		(`tabEquipment Cost Entry`.`overhead_cost` * HOUR(TIMEDIFF(`end_time`, `start_time`)))
	# 			    	ELSE
	# 			    		((`tabSupplier Quotation Table`.`total_cost_hr`-
	# 			    		(`tabSupplier Quotation Table`.`total_cost_hr`*`tabSupplier Quotation Table`.`discount`/100))*
	# 			    		HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabSupplier Quotation Table`.`std_fuel_consumption`)
	# 				END) , 0) AS equipment_cost
	# 			FROM `tabEquipment Log`
	# 			LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
	# 			LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
	# 			LEFT JOIN `tabSupplier Quotation Table` ON `tabSupplier Quotation Table`.`equipment` = `tabEquipment Profile`.`name`
	# 			LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
	# 			WHERE `tabEquipment Cost Entry`.`date` = (SELECT `date` FROM `tabEquipment Cost Entry` WHERE `date`<= report_date ORDER BY `date` DESC LIMIT 1)
	# 			AND `tabEquipment Log Entry Planned`.`activity_planning` = plan AND `tabEquipment Log`.`report_date` = report_date
	# 			))+
	#
	# 			(SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabItem`.`standard_rate`), 0) AS material_cost
	# 			FROM `tabMaterial Log Entry`
	# 			INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
	# 			INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Log Entry`.`item`
	# 			WHERE `tabMaterial Log Entry`.`activity` = plan AND `tabMaterial Log`.`date` = report_date AND `tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE '')))
	# 		FROM `tabDaily Entry`
	# 		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 		WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date`  LIKE '', `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 		GROUP BY project
	# 		""", {"start_date" : filters.start_date, "end_date" : filters.end_date, "project" : filters.project}, as_list=1)
	#
	#
	#
	# 	# col = ["Project",  "Date", "Activity", "Income", "Expense"]
	# 	col = get_columns()
	# 	data = add_total_row(col, data)
	# 	return col, data;


def get_columns():
	columns = [
		{
			"fieldname": "planning",
			"fieldtype": "HTML",
			"label": _("Planning"),
			"width": 300
		},
		{
			"fieldname": "pla_st",
			"fieldtype": "Date",
			"label": _("Planned Start Date"),
			"width": 200
		},
		{
			"fieldname": "pla_en",
			"fieldtype": "Date",
			"label": _("Planned End Date"),
			"width": 200
		},
		{
			"fieldname": "pla_dur",
			"fieldtype": "Float",
			"label": _("Planned Duration (Days)"),
			"width": 250
		},
		{
			"fieldname": "act_st",
			"fieldtype": "Date",
			"label": _("Actual Start Date"),
			"width": 200
		},
		{
			"fieldname": "act_en",
			"fieldtype": "Date",
			"label": _("Actual End Date"),
			"width": 200
		},
		{
			"fieldname": "act_dur",
			"fieldtype": "Float",
			"label": _("Actual Duration (Days)"),
			"width": 250
		},
		{
			"fieldname": "rem_dur",
			"fieldtype": "Float",
			"label": _("Remaining Duration (Days)"),
			"width": 250
		},
		{
			"fieldname": "health_check",
			"fieldtype": "HTML",
			"label": _("Status "),
			"width": 150
		},
		{
			"fieldname": "ov_pg",
			"fieldtype": "Data",
			"label": _("Overall Progress %"),
			"width": 250
		},
		{
			"fieldname": "activity_group",
			"fieldtype": "Link",
			"label": _("Parent"),
			"options": "Activity Item Group",
			# "hidden": 1,
			# "print_hide": 1
		},
		{
			"fieldname": "project",
			"fieldtype": "Link",
			"label": _("Parent"),
			"options": "Construction Project",
			# "hidden": 1,
			# "print_hide": 1
		}
	]
	return columns


def add_total_row(columns, result):
	total_row = [""] * len(columns)
	for row in result:
		if (row.get('is_group') or False):
			continue
		for i, col in enumerate(columns):
			if isinstance(row[col['fieldname']], int) or isinstance(row[col['fieldname']], float):
				total_row[i] = round(flt(total_row[i]) + flt(row[col['fieldname']]), 2)

	total_row[0] = "<b>Total</b>"
	if len(result) > 0:
		result.append([""] * len(columns))
		result.append(total_row)
	return result

	# Documentation
	# This report is vast and include multiple tables
	# Here we describe how to get each column and what are those columns mean
	#
	#
	#	1, Date - is the report date (The date selected when daily entry inserted)
	#			- Table ==>	`tabDaily Entry` (Daily Entry)
	#			- Calculation ==>	no calculation
	#
	#	2, Planning - is the name in Activity Planning. It is automatically generated in the sysytem.
	#				- Table ==>	`tabActivity Planning` (Activity Planning)
	#				- Calculation ==>	no calculation
	#
	#	3, Activity - is the name of activity given when the activity entered. It is referenced in Activity Planning
	#				- Table ==> `tabActivity Item` (Activity Item)
	#				- Calculation ==> no calculation
	#
	#	4, Unit - is the unit given when the Activity Item inserted
	#			- Table ==> `tabActivity Item` (Activity Item)
	#			- Calculation ==> no calculation
	#
	#	5, Rate - is the unit rate given when the Activity Item inserted
	#			- Table ==> `tabActivity Item` (Activity Item)
	#			- Calculation ==> no calculation
	#
	#	6, Contract Amt - is the Birr amount of the planned acticity. It is automatically calculated by multiplying unit rate and contract qty
	#					- Table ==>	`tabActivity Planning` (Activity Planning)
	#					- Calculation ==> (unit_rate * contract_qty) ... but its is calculated when the form is submitted.
	#
	#	7, Contact Qty 	- is the qty work to be done base on the unit given
	#					- Table ==>	`tabActivity Planning` (Activity Planning)
	#					- Calculation ==> no calculation
	#
	#	8, Planned Amt 	- is the the expected work done upto the report day based on daily_load (including repor date)
	#					- Table ==> `tabDaily Entry` (to get how many days worked upto report date) and `tabActivity Planning` (to get daily load)
	#					- Calculation ==> Number of reports or daily entries upto report date * daily load
	#
	#	9, Done Qty - is the qty enetered when the Daily Entry is submitted
	#				- Table ==> `tabDaily Entry`
	#				- Calculation ==> no calculation
	#
	#	10, Daily Load Avg 	- is calculated to find the average done qty based on the report date
	#						- Table ==> `tabDaily Entry` (Daily Entry)
	#						- Calculation ==> The sum of done qty / the count of reports (Daily entry) or worked days
	#
	#
	#	11, Daily Load 	- is the avarage qty of contract qty for working days
	#					- Table ==> `tabActivity Planning` (Activity Planning)
	#					- Calculation ==> (contract_qty / working_days) ... but its is calculated when the form is submitted.
	#
	#
	#	12, Remaining Qty 	- is the remaining qty of work
	#						- Table ==> `tabDaily Entry` ()
	#						- Calculation ==> contract qty - sum of done qty unto the report date
	#
	#
	#	13, Income -
	#
	#
	#
	#
	#

	# Prev sql > b4 comme

	# SELECT `tabDaily Entry`.`date` as report_date,
	# 		`tabActivity Planning`.`name` as plan,
	# 		`tabActivity Item`.`activity`,
	# 		`tabActivity Item`.`unit`,
	# 		`tabActivity Item`.`unit_rate`,
	# 		`contract_amount`,
	# 		`contract_quantity`,
	# 			((SELECT COUNT(*)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date)  AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) * `daily_load`),
	# 			`tabActivity Entry`.`amount`,
	#
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) /
	# 			(SELECT COUNT(*)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) ,
	#
	# 			`daily_load`,
	#
	# 			`contract_quantity`-
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan),
	#
	# 			`contract_amount`*
	# 			(SELECT SUM(`tabActivity Entry`.`amount`)
	# 			FROM `tabDaily Entry`
	# 			INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 			WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date` < report_date, `tabDaily Entry`.`date` BETWEEN %(start_date)s AND report_date) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	# 			AND `tabActivity Planning`.`name` = plan) /
	# 			`contract_quantity`,
	#
	#
	#
	# 			(SELECT IFNULL(SUM(
	# 			CASE
	# 				WHEN (`tabHuman Resource Request`.`monthly_salary` != 0 ) THEN
	# 					(`tabHuman Resource Request`.`monthly_salary`/30) * `tabHR Log Entry`.`qty`
	# 				ELSE
	# 					`tabHuman Resource Request`.`daily_payment` * `tabHR Log Entry`.`qty`
	# 			END), 0) AS hr_cost
	# 			FROM `tabHR Log Entry`
	# 			INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
	# 			INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
	# 			INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`name`
	# 			WHERE `tabHR Log`.`date` = report_date AND `tabHR Log`.`project` = IFNULL(%(project)s,  `tabHR Log`.`project` LIKE '') +
	#
	# 			(SELECT IFNULL(SUM(
	# 				CASE
	# 			    	WHEN `tabEquipment Profile`.`owner` = "Own" THEN
	# 			    		(`tabEquipment Cost Entry`.`total_cost_hr` * HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabEquipment Cost Entry`.`std_fuel_consumption`)+
	# 			    		(`tabEquipment Cost Entry`.`overhead_cost` * HOUR(TIMEDIFF(`end_time`, `start_time`)))
	# 			    	ELSE
	# 			    		((`tabSupplier Quotation Table`.`total_cost_hr`-
	# 			    		(`tabSupplier Quotation Table`.`total_cost_hr`*`tabSupplier Quotation Table`.`discount`/100))*
	# 			    		HOUR(TIMEDIFF(`end_time`, `start_time`)))+
	# 			    		(`range` / `tabSupplier Quotation Table`.`std_fuel_consumption`)
	# 				END) , 0) AS equipment_cost
	# 			FROM `tabEquipment Log`
	# 			LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
	# 			LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
	# 			LEFT JOIN `tabSupplier Quotation Table` ON `tabSupplier Quotation Table`.`equipment` = `tabEquipment Profile`.`name`
	# 			LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
	# 			WHERE `tabEquipment Cost Entry`.`date` = (SELECT `date` FROM `tabEquipment Cost Entry` WHERE `date`<= report_date ORDER BY `date` DESC LIMIT 1)
	# 			AND `tabEquipment Log Entry Planned`.`activity_planning` = plan AND `tabEquipment Log`.`report_date` = report_date)) +
	#
	# 			(SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabItem`.`standard_rate`), 0) AS material_cost
	# 			FROM `tabMaterial Log Entry`
	# 			INNER JOIN `tabActivity Planning` ON `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.`name`
	# 			INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
	# 			INNER JOIN `tabItem` ON `tabItem`.`name` = `tabMaterial Log Entry`.`item`
	# 			WHERE `tabMaterial Log Entry`.`activity` = plan AND `tabMaterial Log`.`date` = report_date AND `tabMaterial Log`.`project` = IFNULL(%(project)s,  `tabMaterial Log`.`project` LIKE ''))
	#
	# 		FROM `tabDaily Entry`
	# 		INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`parent` = `tabDaily Entry`.`name`
	# 		INNER JOIN `tabActivity Planning` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.`name`
	# 		INNER JOIN `tabActivity Item` ON `tabActivity Item`.`name` = `tabActivity Planning`.`activity`
	# 		WHERE IF(ISNULL(%(start_date)s), `tabDaily Entry`.`date`  LIKE '', `tabDaily Entry`.`date` BETWEEN %(start_date)s AND %(end_date)s) AND `tabDaily Entry`.`project` = IFNULL(%(project)s,  `tabDaily Entry`.`project` LIKE '')
	#

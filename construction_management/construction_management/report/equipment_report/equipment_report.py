# Copyright (c) 2013, Zoorya Technologies and contributors
# For license information, please see license.txt


from __future__ import unicode_literals
import frappe
import frappe
from frappe import _
from frappe.utils import flt, cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations
import frappe.desk.reportview
from frappe.permissions import get_role_permissions


def execute(filters=None):
    columns, data = [], []
    columns = get_columns()

    activ = "%%"
    equip = "%%"
    proj = "%%"

    if (filters.get("project")):
        proj = filters.get("project")
    if (filters.get("activity")):
        activ = filters.get("activity")
    if (filters.get("equipment")):
        equip = filters.get("equipment")
    start_date = "%%"
    if (filters.get("start_date")):
        start_date = filters.get("start_date")
    end_date = "%%"
    if (filters.get("end_date")):
        end_date = filters.get("end_date")

    data = frappe.db.sql("""SELECT * FROM (
       SELECT `tabEquipment Log`.`equipment` as `eq_op`,
                          `tabEquipment Log`.`report_date` as `eq_dt`,
                          `tabEquipment Log`.`project` as `eq_pr`,
                          `tabEquipment Profile`.`owner` as `eq_ow`,
       `tabEquipment Log`.`dur_unit` as `eq_dur`,
       `tabEquipment Log`.`dur_rate` as `eq_durate`,
       `cost`.`utilization_factor` as `cost_util`,
       0                                                         as idle_hr,
       `tabEquipment Log Entry Planned`.`duration`               as working_hr,
       0                                                         as down_hr,
       ROUND(`tabEquipment Log Entry Planned`.`productivity`, 2) as prod,
       ROUND(`tabEquipment Log Entry Planned`.`cost`, 2) as `costing`
                   FROM ((`tabEquipment Log`
                       inner JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`)
                       inner JOIN `tabEquipment Contract` as cost ON `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and
                       `cost`.`modified` = (SELECT(MAX(`modified`))
                       FROM `tabEquipment Contract`
                       WHERE `equipment_profile` = `tabEquipment Log`.`equipment`) )
                       inner JOIN `tabEquipment Log Entry Planned`
                   ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
                   WHERE `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                     AND `tabEquipment Log Entry Planned`.`activity_planning` LIKE
                       IFNULL(%(act)s, `tabEquipment Log Entry Planned`.`activity_planning` LIKE '')
                     AND `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE '')
                     AND IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date` LIKE "%%",
                       `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)

                   UNION ALL

                   SELECT `tabEquipment Log`.`equipment` as `eq_op`,
                          `tabEquipment Log`.`report_date` as `eq_dt`,
                          `tabEquipment Log`.`project` as `eq_pr`,
                          `tabEquipment Profile`.`owner` as `eq_ow`,
                          `tabEquipment Log`.`dur_unit` as `eq_dur`,
                          `tabEquipment Log`.`dur_rate` as `eq_durate`,
                          `cost`.`utilization_factor` as `cost_util`,
                       0                                                           as idle_hr,
                       `tabEquipment Log Entry Unplanned`.`duration`               as working_hr,
                       0                                                           as down_hr,
                       ROUND(`tabEquipment Log Entry Unplanned`.`productivity`, 2) as prod,
                       ROUND(`tabEquipment Log Entry Unplanned`.`cost`, 2) as `costing`
                   FROM ((`tabEquipment Log`
                       inner JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`)
                       inner JOIN `tabEquipment Contract` as cost ON `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and
                       `cost`.`modified` = (SELECT(MAX(`modified`))
                       FROM `tabEquipment Contract`
                       WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
                       inner JOIN `tabEquipment Log Entry Unplanned`
                   ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
                   WHERE `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                     AND `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE '')
                     AND IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date` LIKE "%%",
                       `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
                   UNION ALL
                   SELECT `tabEquipment Log`.`equipment` as `eq_op`,
                          `tabEquipment Log`.`report_date` as `eq_dt`,
                          `tabEquipment Log`.`project` as `eq_pr`,
                          `tabEquipment Profile`.`owner` as `eq_ow`,
                          `tabEquipment Log`.`dur_unit` as `eq_dur`,
                          `tabEquipment Log`.`dur_rate` as `eq_durate`,
                          `cost`.`utilization_factor` as `cost_util`,
                       IF(STRCMP(`tabEquipment Status Entry`.`status`, "Payable Idle") = 0, (`tabEquipment Status Entry`.`duration`),
                       0)                                                                                                     as idle_hr,
                       0                                                                                                         as working_hr,
                       IF(STRCMP(`tabEquipment Status Entry`.`status`, "Down") = 0, (`tabEquipment Status Entry`.`duration`),
                       0)                                                                                                     as down_hr,
                       0                                                                                                         as prod,
                       ROUND(`tabEquipment Status Entry`.`cost`, 2) as `costing`
                   FROM ((`tabEquipment Log`
                       inner JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`)
                       inner JOIN `tabEquipment Contract` as cost ON `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and
                       `cost`.`modified` = (SELECT(MAX(`modified`))
                       FROM `tabEquipment Contract`
                       WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
                       inner JOIN `tabEquipment Status Entry` ON `tabEquipment Status Entry`.`parent` = `tabEquipment Log`.`name`
                   WHERE `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                     AND `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE '')
                     AND IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date` LIKE "%%",
                       `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
                   UNION ALL

                   SELECT `tabEquipment Log`.`equipment` as `eq_op`,
                          `tabEquipment Log`.`report_date` as `eq_dt`,
                          `tabEquipment Log`.`project` as `eq_pr`,
                          `tabEquipment Profile`.`owner` as `eq_ow`,
                          `tabEquipment Log`.`dur_unit` as `eq_dur`,
                          `tabEquipment Log`.`dur_rate` as `eq_durate`,
                          `cost`.`utilization_factor` as `cost_util`,
                       0                                                       as idle_hr,
                       `tabMachine Log Entry Planned`.`duration`               as working_hr,
                       0                                                       as down_hr,
                       ROUND(`tabMachine Log Entry Planned`.`productivity`, 2) as prod,
                       ROUND(`tabMachine Log Entry Planned`.`cost`, 2) as `costing`
                   FROM ((`tabEquipment Log`
                       inner JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`)
                       inner JOIN `tabEquipment Contract` as cost ON `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and
                       `cost`.`modified` = (SELECT(MAX(`modified`))
                       FROM `tabEquipment Contract`
                       WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
                       inner JOIN `tabMachine Log Entry Planned`
                   ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
                   WHERE `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                     AND `tabMachine Log Entry Planned`.`activity_planning` LIKE
                       IFNULL(%(act)s, `tabMachine Log Entry Planned`.`activity_planning` LIKE '')
                     AND `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE '')
                     AND IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date` LIKE "%%",
                       `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
                   UNION ALL

                   SELECT `tabEquipment Log`.`equipment` as `eq_op`,
                          `tabEquipment Log`.`report_date` as `eq_dt`,
                          `tabEquipment Log`.`project` as `eq_pr`,
                          `tabEquipment Profile`.`owner` as `eq_ow`,
                          `tabEquipment Log`.`dur_unit` as `eq_dur`,
                          `tabEquipment Log`.`dur_rate` as `eq_durate`,
                          `cost`.`utilization_factor` as `cost_util`,
                       0                                                         as idle_hr,
                       `tabMachine Log Entry Unplanned`.`duration`               as working_hr,
                       0                                                         as down_hr,
                       ROUND(`tabMachine Log Entry Unplanned`.`productivity`, 2) as prod,
                       ROUND(`tabMachine Log Entry Unplanned`.`cost`, 2) as `costing`
                   FROM ((`tabEquipment Log`
                       inner JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`)
                       inner JOIN `tabEquipment Contract` as cost ON `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and
                       `cost`.`modified` = (SELECT(MAX(`modified`))
                       FROM `tabEquipment Contract`
                       WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
                       inner JOIN `tabMachine Log Entry Unplanned`
                   ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
                   WHERE `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                     AND `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE '')
                     AND IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date` LIKE "%%",
                       `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)

               )
AS table1
GROUP BY (`eq_op` & `eq_dt`)
""", {"proj": proj, "act": activ, "eqp": equip, "start_date": start_date, "end_date": end_date}, as_list=1)
    col = ["Equipment", "Date", "Project", "Ownership", "Unit", "Rate (ETB/unit)",
           "% Utilization", "Idle Hr", "Working Hr", "Down Hr", "Productivity", "Total Price (ETB)"]
    data = add_total_row(col, data)
    return columns, data


def get_columns():
    columns = [
        _("Equipment") + ":Link/Equipment Profile:150",
        _("Date") + ":Data:90",
        _("Project") + ":Link/Construction Project:150",
        _("Ownership") + ":Data:75",
        _("Unit") + ":Data:75",
        _("Rate (ETB/unit)") + ":Currency:100",
        _("% Utilization") + ":data:100",
        _("Idle") + ":Data:70",
        _("Working") + ":Data:100",
        _("Down") + ":Data:80",
        _("Productivity %") + ":Data:130",
        _("Total Price (ETB)") + ":Currency:130"
    ]
    return columns


def add_total_row(columns, result):
    total_row = [""] * len(columns)
    for row in result:
        for i, col in enumerate(columns):
            if isinstance(row[i], int) or isinstance(row[i], float):
                total_row[i] = flt(total_row[i]) + flt(row[i])

    total_row[0] = "<b>Total</b>"
    if (len(result) > 0):
        result.append(total_row)
    return result

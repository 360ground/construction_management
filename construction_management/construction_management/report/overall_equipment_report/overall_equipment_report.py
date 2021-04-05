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
    proj = "%%"
    activ = "%%"
    equip = "%%"
    if(filters.get("project")):
        proj = filters.get("project")
    if(filters.get("activity")):
        activ = filters.get("activity")
    if(filters.get("equipment")):
        equip = filters.get("equipment")
    fuletype = "%%"
    if(filters.get("fuel_type")):
        fuletype = filters.get("fuel_type")
    start_date = "%%"
    if(filters.get("start_date")):
        start_date = filters.get("start_date")
    end_date = "%%"
    if(filters.get("end_date")):
        end_date = filters.get("end_date")
    data = frappe.db.sql("""
     SELECT
    plat,
    dat,
    owner,
    `dur_unit`,
    rate,
    urate,
    sum(idle_hr),
    sum(down_hr),
    sum(working_hr),
    round((sum(working_hr)/(sum(down_hr)+sum(working_hr)+sum(idle_hr))) *100,2),
    (sum(working_hr)+sum(idle_hr))*rate,
    unit,
    sum(qty),
    sum(qtyp),
    sum(stdqty),
    sum(unitp),
    sum(eff),
    sum(total_cost)
    from
        (
        (
        SELECT
        `tabEquipment Log`.`equipment` as plat,
        `tabEquipment Log`.`report_date` as dat,
        `tabEquipment Profile`.`owner` as owner,
        `cost`.`dur_unit` as `dur_unit`,
        `cost`.`rate` as rate,
        `cost`.`utilization_factor` as urate,
        sum(0) as idle_hr,
        sum(0) as down_hr,
        sum(ROUND((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Planned`.`start_time`,`tabEquipment Log Entry Planned`.`end_time`))/60,2)) as working_hr,
        `tabEquipment Profile`.`unit` as unit,
        sum(0) as qty,
        sum(0) as qtyp,
        sum(0) as stdqty,
        0 as unitp,
        sum(0) as eff,
        ROUND(sum(`cost`.`rate`* (
        ((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Planned`.`start_time`,`tabEquipment Log Entry Planned`.`end_time`))/60) )),2) as equipcost,
        sum(0) as total_cost
        FROM
        ((`tabEquipment Log`
        inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
        inner JOIN `tabEquipment Contract` as cost    ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and `cost`.`modified` = (SELECT(MAX(`modified`)) FROM `tabEquipment Contract` WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
        inner JOIN `tabEquipment Log Entry Planned`   ON  `tabEquipment Log Entry Planned`.`parent` 		  	= `tabEquipment Log`.`name`
        WHERE
        `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
        AND
        `tabEquipment Log Entry Planned`.`activity_planning` LIKE IFNULL(%(act)s, `tabEquipment Log Entry Planned`.`activity_planning` LIKE '')
        AND
        `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
        AND
        IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
        GROUP BY dat,plat
        )
    union All
        (
        SELECT
        `tabEquipment Log`.`equipment` as plat,
        `tabEquipment Log`.`report_date` as dat,
        `tabEquipment Profile`.`owner` as owner,
        `cost`.`dur_unit` as `dur_unit`,
        `cost`.`rate` as rate,
        `cost`.`utilization_factor` as urate,
        sum(0) as idle_hr,
        sum(0) as down_hr,
        ROUND((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Unplanned`.`start_time`,`tabEquipment Log Entry Unplanned`.`end_time`))/60,2) as working_hr,
        `tabEquipment Profile`.`unit` as unit,
        sum(0) as qty,
        sum(0) as qtyp,
        sum(0) as stdqty,
        0 as unitp,
        sum(0) as eff,
        ROUND(`cost`.`rate`* (
        ((TIMESTAMPDIFF(minute,`tabEquipment Log Entry Unplanned`.`start_time`,`tabEquipment Log Entry Unplanned`.`end_time`))/60) ),2)as equipcost,
        sum(0) as total_cost
        FROM
        ((`tabEquipment Log`
        inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
        inner JOIN `tabEquipment Contract` as cost    ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and `cost`.`modified` = (SELECT(MAX(`modified`)) FROM `tabEquipment Contract` WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
        inner JOIN `tabEquipment Log Entry Unplanned` ON  `tabEquipment Log Entry Unplanned`.`parent`		 = `tabEquipment Log`.`name`
        WHERE
        `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
        AND
        `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
        AND
        IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
        GROUP BY dat,plat
        )
    union all
        (
        SELECT
        `tabEquipment Log`.`equipment` as plat,
        `tabEquipment Log`.`report_date` as dat,
        `tabEquipment Profile`.`owner` as owner,
        `cost`.`dur_unit` as `dur_unit`,
        `cost`.`rate` as rate,
        `cost`.`utilization_factor` as urate,
        sum(IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
        ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0)) as idle_hr,
        sum(IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Down") = 0,(
        ROUND(TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60,2)),0)) as down_hr,
        sum(0) as working_hr,
        `tabEquipment Profile`.`unit` as unit,
        sum(0) as qty,
        sum(0) as qtyp,
        sum(0) as stdqty,
        0 as unitp,
        sum(0) as eff,
        `cost`.`rate`* ((IF(  STRCMP(`tabEquipment Status Entry`.`status`,"Payable Idle") = 0,(
        TIMESTAMPDIFF(minute,`tabEquipment Status Entry`.`start_time`,`tabEquipment Status Entry`.`end_time`)/60),0))
        ) as equipcost,
        sum(0) as total_cost
        FROM
        ((`tabEquipment Log`
        inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
        inner JOIN `tabEquipment Contract` as cost    ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and `cost`.`modified` = (SELECT(MAX(`modified`)) FROM `tabEquipment Contract` WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
        inner JOIN `tabEquipment Status Entry`        ON  `tabEquipment Status Entry`.`parent` 				 = `tabEquipment Log`.`name`
        WHERE
        `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
        AND
        `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
        AND
        IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
        GROUP BY dat,plat
        )
        
        union All
        
        (
                SELECT
                `tabEquipment Log`.`equipment` as plat,
                `tabEquipment Log`.`report_date` as dat,
                `tabEquipment Profile`.`owner` as owner,
                `cost`.`dur_unit` as `dur_unit`,
                `cost`.`rate` as rate,
                `cost`.`utilization_factor` as urate,
                sum(0) as idle_hr,
                sum(0) as down_hr,
                sum(ROUND((TIMESTAMPDIFF(minute,`tabMachine Log Entry Planned`.`start_time`,`tabMachine Log Entry Planned`.`end_time`))/60,2)) as working_hr,
                `tabEquipment Profile`.`unit` as unit,
                sum(0) as qty,
                sum(0) as qtyp,
                sum(0) as stdqty,
                0 as unitp,
                sum(0) as eff,
                ROUND(sum(`cost`.`rate`* (
                ((TIMESTAMPDIFF(minute,`tabMachine Log Entry Planned`.`start_time`,`tabMachine Log Entry Planned`.`end_time`))/60) )),2) as equipcost,
                sum(0) as total_cost
                FROM
                ((`tabEquipment Log`
                inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
                inner JOIN `tabEquipment Contract` as cost    ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and `cost`.`modified` = (SELECT(MAX(`modified`)) FROM `tabEquipment Contract` WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
                inner JOIN `tabMachine Log Entry Planned`   ON  `tabMachine Log Entry Planned`.`parent` 		  	= `tabEquipment Log`.`name`
                WHERE
                `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                AND
                `tabMachine Log Entry Planned`.`activity_planning` LIKE IFNULL(%(act)s, `tabMachine Log Entry Planned`.`activity_planning` LIKE '')
                AND
                `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
                AND
                IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
        
                GROUP BY dat,plat
                )
        
        
            union All
        
        
                (
                SELECT
                `tabEquipment Log`.`equipment` as plat,
                `tabEquipment Log`.`report_date` as dat,
                `tabEquipment Profile`.`owner` as owner,
                `cost`.`dur_unit` as `dur_unit`,
                `cost`.`rate` as rate,
                `cost`.`utilization_factor` as urate,
                sum(0) as idle_hr,
                sum(0) as down_hr,
                ROUND((TIMESTAMPDIFF(minute,`tabMachine Log Entry Unplanned`.`start_time`,`tabMachine Log Entry Unplanned`.`end_time`))/60,2) as working_hr,
                `tabEquipment Profile`.`unit` as unit,
                sum(0) as qty,
                sum(0) as qtyp,
                sum(0) as stdqty,
                0 as unitp,
                sum(0) as eff,
                ROUND(`cost`.`rate`* (
                ((TIMESTAMPDIFF(minute,`tabMachine Log Entry Unplanned`.`start_time`,`tabMachine Log Entry Unplanned`.`end_time`))/60) ),2)as equipcost,
                sum(0) as total_cost
                FROM
                ((`tabEquipment Log`
                inner JOIN `tabEquipment Profile`             ON  `tabEquipment Profile`.`name`                        = `tabEquipment Log`.`equipment`)
                inner JOIN `tabEquipment Contract` as cost    ON  `cost`.`equipment_profile` = `tabEquipment Log`.`equipment` and `cost`.`modified` = (SELECT(MAX(`modified`)) FROM `tabEquipment Contract` WHERE `equipment_profile` = `tabEquipment Log`.`equipment`))
                inner JOIN `tabMachine Log Entry Unplanned` ON  `tabMachine Log Entry Unplanned`.`parent`		 = `tabEquipment Log`.`name`
                WHERE
                `tabEquipment Log`.`project` LIKE IFNULL(%(proj)s, `tabEquipment Log`.`project` LIKE '')
                AND
                `tabEquipment Log`.`equipment` LIKE IFNULL(%(eqp)s, `tabEquipment Log`.`equipment` LIKE'')
                AND
                IF(ISNULL(%(start_date)s), `tabEquipment Log`.`report_date`  LIKE "%%", `tabEquipment Log`.`report_date` BETWEEN %(start_date)s AND %(end_date)s)
                GROUP BY dat,plat
                )
        union All
         
        (
        SELECT
        `tabFuel Log Entry`.`plate` as plat,
        `tabMaterial Log`.`date` as dat,
        `tabEquipment Profile`.`owner` as owner,
        `cost`.`dur_unit` as `dur_unit`,
        `cost`.`rate` as rate,
        `cost`.`utilization_factor` as urate,
        sum(0) as idle_hr,
        sum(0) as down_hr,
        sum(0) as working_hr,
        `tabEquipment Profile`.`unit` as unit,
        Sum(`tabFuel Log Entry`.`qty`) as qty,
        (`tabFuel Log Entry`.`qty`/(`tabFuel Log Entry`.`odometer_reading_engine_hour`-`tabFuel Log Entry`.`previous_reading`)) as qtyp,
        `tabEquipment Profile`.`standard_fuel_consumption` as stdqty,
        ROUND(`tabFuel Log Entry`.`unit_price`,2) as unitp,
        Round(AVG( ((`tabEquipment Profile`.`standard_fuel_consumption`)/((`tabFuel Log Entry`.`qty`/(`tabFuel Log Entry`.`odometer_reading_engine_hour`-`tabFuel Log Entry`.`previous_reading`))))*100) ,2) as eff,
        0 as equipcost,
        ROUND(sum(`tabFuel Log Entry`.`qty`*`tabFuel Log Entry`.`unit_price`),2) AS total_cost
        FROM
        ((`tabFuel Log Entry`
        INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`)
        inner JOIN `tabEquipment Contract` as cost    ON  `cost`.`equipment_profile` = `tabFuel Log Entry`.`plate` and `cost`.`modified` = (SELECT(MAX(`modified`)) FROM `tabEquipment Contract` WHERE `equipment_profile` = `tabFuel Log Entry`.`plate`))
        INNER JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabFuel Log Entry`.`plate`
        WHERE
        `tabFuel Log Entry`.`plate` LIKE IFNULL(%(eqp)s, `tabFuel Log Entry`.`plate` LIKE '')
        AND
        `tabEquipment Profile`.`plate` LIKE IFNULL(%(plt)s, `tabEquipment Profile`.`plate` LIKE '')
        AND
        `tabEquipment Profile`.`fuel_type` LIKE IFNULL(%(futyp)s, `tabEquipment Profile`.`fuel_type` LIKE'')
        AND
        IF(ISNULL(%(start_date)s), `tabMaterial Log`.`date`  LIKE "%%", `tabMaterial Log`.`date` BETWEEN %(start_date)s AND %(end_date)s)
        GROUP BY dat,plat
        )
           
        )
    as table1
    GROUP BY dat,plat
    """, {"proj": proj, "act": activ, "plt": equip, "futyp": fuletype, "eqp": equip, "start_date": start_date, "end_date": end_date}, as_list=1)
    
    col = ["Plate", "Date", "Ownership", "Unit", "Rate(ETB/unit)", "% Utilization",  "Idle", "Down", "Working", "% Availability", "Total Working (ETB)", "Energy Unit", "Total Energy Unit", "Actual (Energy Unit/hr)",
           "Standard (Energy Unit/unit)", "Rate (per Energy Unit)", "% Energy Efficiency", "Total Fuel Price"]
    data = add_total_row(col, data)
    return columns, data


def get_columns():
    columns = [
        _("Plate") + ":Link/Equipment Profile:150",
        _("Date") + ":Data:80",
        _("Ownership") + ":Data:75",
        _("Unit") + ":Data:75",
        _("Rate(ETB/unit)") + ":Currency:100",
        _("% Utilization") + ":data:100",
        _("Idle") + ":Data:70",
        _("Down") + ":Data:80",
        _("Working") + ":Data:100",
        _("% Availability") + ":data:100",
        _("Total Working (ETB)") + ":Currency:100",
        _("Energy Unit") + ":Data:75",
        _("Total Energy Unit") + ":Data:75",
        _("Actual (Energy Unit/hr)") + ":150",
        _("Standard (Energy Unit/hr)") + ":170",
        _("Rate (per Energy Unit)") + ":Currency:100",
        _("% Energy Efficiency") + ":data:100",
        _("Total Fuel Price") + ":Currency:100"
    ]
    return columns


def add_total_row(columns, result):
    total_row = [""]*len(columns)
    for row in result:
        for i, col in enumerate(columns):
            if isinstance(row[i], int) or isinstance(row[i], float):
                total_row[i] = round(flt(total_row[i]) + flt(row[i]), 2)

    total_row[0] = "<b>Total</b>"
    if(len(result)>0):
    	result.append(total_row)
    return result


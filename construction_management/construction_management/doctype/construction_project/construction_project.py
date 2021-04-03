# -*- coding: utf-8 -*-
# Copyright (c) 2017, Zoorya Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import json
from frappe.utils import flt,cstr
from frappe.modules import scrub, get_module_path
from frappe.utils import flt, cint, get_html_format
from frappe.translate import send_translations

class ConstructionProject(Document):
    @frappe.whitelist()
    def helloworld(self):
        return self.name
    @frappe.whitelist()
    def mini_finance_query(self):
        return {
            "full": get_finances_full(self.name),
            "previous": get_finances_previous(self.name),
            "today": get_finances_today(self.name),
            "todate": get_finances_todate(self.name)
        }

def get_finances_today(project):
    columns, data = [], []
    data  = frappe.db.sql("""
    SELECT 
    SUM(`activity`.`contract_at`) as income,
    SUM(`activity`.`complete_expense`) as expense,
    `tabConstruction Project`.`contract_amount` - `activity`.`complete_expense` as profit_etb,
    ((`tabConstruction Project`.`contract_amount` - `activity`.`complete_expense`) / `tabConstruction Project`.`contract_amount`) as profit_margin
    FROM (
    `tabConstruction Project`
    Right outer JOIN (SELECT
            `tabActivity Planning`.project,
        `tabActivity Planning`.name, 
        
        ROUND(`contract_amount`,2),
        `hr_cost`,
         `eq_pl`,
          `eq_upl`,
          `eq_pl` + `eq_upl`,
           `ma_pl`,
            `ma_upl`,
            `ma_pl` + `ma_upl`,
             `ma_cost`,
              `fuel_cost`,
            SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`), 
        ROUND(`tabActivity Planning`.`overhead`,2),
        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00),2),

        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`) as `complete_expense` ,
        
        ROUND(`tabActivity Planning`.`contract_amount`,2) as `contract_at`,
        
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2),
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2) - (ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`))
        FROM 
             `tabActivity Planning`
             Right outer JOIN (SELECT 
             
             (SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
                FROM `tabHR Log Entry`
                INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
                INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
                INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
                WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
                And 
                `tabHuman Resource Request`.`project` = IFNULL(%(project)s,  `tabHuman Resource Request`.`project` LIKE '')
            AND `tabHuman Resource Request`.`project` = `tabActivity Planning`.project
            AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabHR Log`.`date`) = 0
            AND `tabHR Log`.`project`=	`tabActivity Planning`.project
            GROUP BY `tabHuman Resource Request`.`project`
            ),0)) as `hr_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`) ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1) 
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))

            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE
            `tabEquipment Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) = 0
            ),0)) as `eq_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabEquipment Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) = 0
            ),0)) as `eq_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) = 0
            ),0)) as `ma_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) = 0
            ),0)) as `ma_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
            FROM `tabMaterial Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
            WHERE `tabMaterial Log Entry`.`activity`= `tabActivity Planning`.name 
            AND `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.name 
            AND datediff(day, CURDATE() , `tabMaterial Log`.`date`) = 0
            ),0)) as `ma_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
            FROM `tabFuel Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
            WHERE `tabFuel Log Entry`.`activity`= `tabActivity Planning`.name 
            AND `tabFuel Log Entry`.`activity` = `tabActivity Planning`.name ),0)
            AND datediff(day, CURDATE() , `tabMaterial Log`.`date`) = 0) as `fuel_cost`,
            `tabActivity Planning`.`name` as `activity` 
            FROM `tabActivity Planning`) as `expense_repo` on `expense_repo`.`activity` = `tabActivity Planning`.`name`
    ) as `activity` ON `activity`.`project` = `tabConstruction Project`.`name`
    )
    WHERE 
    `tabConstruction Project`.`name` = %(project)s
        
        """
                          , {"project":project, "name": None}, as_list=1)

    return data

def get_finances_previous(project):
    columns, data = [], []
    data  = frappe.db.sql("""
    SELECT 
    SUM(`activity`.`contract_at`) as income,
    SUM(`activity`.`complete_expense`) as expense,
    `tabConstruction Project`.`contract_amount` - `activity`.`complete_expense` as profit_etb,
    ((`tabConstruction Project`.`contract_amount` - `activity`.`complete_expense`) / `tabConstruction Project`.`contract_amount`) as profit_margin
    FROM (
    `tabConstruction Project`
    Right outer JOIN (SELECT
            `tabActivity Planning`.project,
        `tabActivity Planning`.name, 
        
        ROUND(`contract_amount`,2),
        `hr_cost`,
         `eq_pl`,
          `eq_upl`,
          `eq_pl` + `eq_upl`,
           `ma_pl`,
            `ma_upl`,
            `ma_pl` + `ma_upl`,
             `ma_cost`,
              `fuel_cost`,
            SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`), 
        ROUND(`tabActivity Planning`.`overhead`,2),
        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00),2),

        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`) as `complete_expense` ,
        
        ROUND(`tabActivity Planning`.`contract_amount`,2) as `contract_at`,
        
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2),
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2) - (ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`))
        FROM 
             `tabActivity Planning`
             Right outer JOIN (SELECT 
             
             (SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
                FROM `tabHR Log Entry`
                INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
                INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
                INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
                WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
                And 
                `tabHuman Resource Request`.`project` = IFNULL(%(project)s,  `tabHuman Resource Request`.`project` LIKE '')
            AND `tabHuman Resource Request`.`project` = `tabActivity Planning`.project
            AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabHR Log`.`date`) < 0
            AND `tabHR Log`.`project`=	`tabActivity Planning`.project
            GROUP BY `tabHuman Resource Request`.`project`
            ),0)) as `hr_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`) ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1) 
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))

            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE
            `tabEquipment Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) < 0
            ),0)) as `eq_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabEquipment Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) < 0
            ),0)) as `eq_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) < 0
            ),0)) as `ma_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            AND datediff(day, CURDATE() , `tabEquipment Log`.`report_date`) < 0
            ),0)) as `ma_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
            FROM `tabMaterial Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
            WHERE `tabMaterial Log Entry`.`activity`= `tabActivity Planning`.name 
            AND `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.name 
            AND datediff(day, CURDATE() , `tabMaterial Log`.`date`) < 0
            ),0)) as `ma_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
            FROM `tabFuel Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
            WHERE `tabFuel Log Entry`.`activity`= `tabActivity Planning`.name 
            AND `tabFuel Log Entry`.`activity` = `tabActivity Planning`.name ),0)
            AND datediff(day, CURDATE() , `tabMaterial Log`.`date`) < 0) as `fuel_cost`,
            `tabActivity Planning`.`name` as `activity` 
            FROM `tabActivity Planning`) as `expense_repo` on `expense_repo`.`activity` = `tabActivity Planning`.`name`
    ) as `activity` ON `activity`.`project` = `tabConstruction Project`.`name`
    )
    WHERE 
    `tabConstruction Project`.`name` = %(project)s
        
        """
                          , {"project":project, "name": None}, as_list=1)

    return data

def get_finances_todate(project):
    columns, data = [], []
    data  = frappe.db.sql("""
    SELECT 
    SUM(`tabConstruction Project`.`contract_amount`) as income,
    SUM(`activity`.`complete_expense`) as expense,
    `tabConstruction Project`.`contract_amount` - `activity`.`complete_expense` as profit_etb,
    ((`tabConstruction Project`.`contract_amount` - `activity`.`complete_expense`) / `tabConstruction Project`.`contract_amount`) as profit_margin
    FROM (
    `tabConstruction Project`
    Right outer JOIN (SELECT
            `tabActivity Planning`.project,
        `tabActivity Planning`.name, 
        
        ROUND(`contract_amount`,2),
        `hr_cost`,
         `eq_pl`,
          `eq_upl`,
          `eq_pl` + `eq_upl`,
           `ma_pl`,
            `ma_upl`,
            `ma_pl` + `ma_upl`,
             `ma_cost`,
              `fuel_cost`,
            SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`), 
        ROUND(`tabActivity Planning`.`overhead`,2),
        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00),2),

        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`) as `complete_expense` ,
        
        ROUND(`tabActivity Planning`.`contract_amount`,2),
        
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2),
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2) - (ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`))
        FROM 
             `tabActivity Planning`
             Right outer JOIN (SELECT 
             
             (SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
                FROM `tabHR Log Entry`
                INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
                INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
                INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
                WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
                And 
                `tabHuman Resource Request`.`project` = IFNULL(%(project)s,  `tabHuman Resource Request`.`project` LIKE '')
            AND `tabHuman Resource Request`.`project` = `tabActivity Planning`.project
            AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
            AND `tabHR Log`.`project`=	`tabActivity Planning`.project
            GROUP BY `tabHuman Resource Request`.`project`
            ),0)) as `hr_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`) ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1) 
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))

            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabEquipment Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            ),0)) as `eq_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabEquipment Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            ),0)) as `eq_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            ),0)) as `ma_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            ),0)) as `ma_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
            FROM `tabMaterial Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
            WHERE `tabMaterial Log Entry`.`activity`= `tabActivity Planning`.name AND
            `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.name ),0)) as `ma_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
            FROM `tabFuel Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
            WHERE `tabFuel Log Entry`.`activity`= `tabActivity Planning`.name AND
            `tabFuel Log Entry`.`activity` = `tabActivity Planning`.name ),0)) as `fuel_cost`,
             `tabActivity Planning`.`name` as `activity` 
             FROM `tabActivity Planning`) as `expense_repo` on `expense_repo`.`activity` = `tabActivity Planning`.`name`
    ) as `activity` ON `activity`.`project` = `tabConstruction Project`.`name`
    )
    WHERE 
    `tabConstruction Project`.`name` = %(project)s
        
        """
                          , {"project":project, "name": None}, as_list=1)

    return data

def get_finances_full(project):
    columns, data = [], []
    data  = frappe.db.sql("""
    SELECT 
    SUM(`tabConstruction Project`.`contract_amount`) as income,
    SUM(`activity`.`complete_expense`) as expense,
    `tabConstruction Project`.`contract_amount` - `activity`.`complete_expense` as profit_etb,
    ((`tabConstruction Project`.`contract_amount` - `activity`.`complete_expense`) / `tabConstruction Project`.`contract_amount`) as profit_margin
    FROM (
    `tabConstruction Project`
    Right outer JOIN (SELECT
            `tabActivity Planning`.project,
        `tabActivity Planning`.name, 
        
        ROUND(`contract_amount`,2),
        `hr_cost`,
         `eq_pl`,
          `eq_upl`,
          `eq_pl` + `eq_upl`,
           `ma_pl`,
            `ma_upl`,
            `ma_pl` + `ma_upl`,
             `ma_cost`,
              `fuel_cost`,
            SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`), 
        ROUND(`tabActivity Planning`.`overhead`,2),
        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00),2),

        ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`) as `complete_expense` ,
        
        ROUND(`tabActivity Planning`.`contract_amount`,2),
        
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2),
        ROUND((select SUM(`tabActivity Planning`.unit_rate * `tabActivity Entry`.`amount` )
        from 
        `tabActivity Planning`
        INNER JOIN `tabActivity Entry` ON `tabActivity Entry`.`activity` = `tabActivity Planning`.name
        ),2) - (ROUND(SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`)  * (`tabActivity Planning`.`overhead`/100.00)  ,2) + SUM(`hr_cost` + `eq_pl` + `eq_upl` + `ma_pl` + `ma_upl` + `ma_cost` + `fuel_cost`))
        FROM 
             `tabActivity Planning`
             Right outer JOIN (SELECT 
             
             (SELECT IFNULL((SELECT IFNULL(SUM( (`tabHuman Resource Request`.`monthly_salary`* `tabHR Log Entry`.`qty`) ), 0) AS hr_cost
                FROM `tabHR Log Entry`
                INNER JOIN `tabHR Log` ON `tabHR Log Entry`.`parent` = `tabHR Log`.`name`
                INNER JOIN `tabActivity Planning` ON `tabActivity Planning`.`name` = `tabHR Log Entry`.`activity`
                INNER JOIN `tabHuman Resource Request` ON `tabHR Log Entry`.`role` = `tabHuman Resource Request`.`designation`
                WHERE   `tabHR Log`.`project` = IFNULL(NULL,  `tabHR Log`.`project` LIKE '')
                And 
                `tabHuman Resource Request`.`project` = IFNULL(%(project)s,  `tabHuman Resource Request`.`project` LIKE '')
            AND `tabHuman Resource Request`.`project` = `tabActivity Planning`.project
            AND `tabHR Log Entry`.`activity` = `tabActivity Planning`.name
            AND `tabHR Log`.`project`=	`tabActivity Planning`.project
            GROUP BY `tabHuman Resource Request`.`project`
            ),0)) as `hr_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`) ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1) 
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))

            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Planned` ON `tabEquipment Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabEquipment Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            ),0)) as `eq_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabEquipment Log Entry Unplanned` ON `tabEquipment Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabEquipment Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            ),0)) as `eq_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Unplanned` ON `tabMachine Log Entry Unplanned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Unplanned`.`activity` = `tabActivity Planning`.name
            ),0)) as `ma_upl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(

            ( (select rate From `tabEquipment Contract` where (`tabEquipment Contract`.`contract_status`="Active" And `tabEquipment Contract`.`plate`=`tabEquipment Profile`.`plate`)  ORDER BY `tabEquipment Contract`.`modified` DESC LIMIT 1)
            * (HOUR(TIMEDIFF(`end_time`, `start_time`)) + (MINUTE(TIMEDIFF(`end_time`, `start_time`)))/100 ))
            ) , 0) AS equipment_cost
            FROM `tabEquipment Log`
            LEFT JOIN `tabEquipment Profile` ON `tabEquipment Profile`.`name` = `tabEquipment Log`.`equipment`
            LEFT JOIN `tabEquipment Cost Entry` ON `tabEquipment Profile`.`name` = `tabEquipment Cost Entry`.`parent`
            LEFT JOIN `tabMachine Log Entry Planned` ON `tabMachine Log Entry Planned`.`parent` = `tabEquipment Log`.`name`
            WHERE

            `tabMachine Log Entry Planned`.`activity_planning` = `tabActivity Planning`.name
            ),0)) as `ma_pl`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabMaterial Log Entry`.`qty` * `tabMaterial Log Entry`.`unit_price`), 0) AS material_cost
            FROM `tabMaterial Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabMaterial Log Entry`.`parent`
            WHERE `tabMaterial Log Entry`.`activity`= `tabActivity Planning`.name AND
            `tabMaterial Log Entry`.`activity` = `tabActivity Planning`.name ),0)) as `ma_cost`,
            (SELECT IFNULL((SELECT IFNULL(SUM(`tabFuel Log Entry`.`qty` * `tabFuel Log Entry`.`unit_price`), 0) AS fuel_cost
            FROM `tabFuel Log Entry`
            INNER JOIN `tabMaterial Log` ON `tabMaterial Log`.`name` = `tabFuel Log Entry`.`parent`
            WHERE `tabFuel Log Entry`.`activity`= `tabActivity Planning`.name AND
            `tabFuel Log Entry`.`activity` = `tabActivity Planning`.name ),0)) as `fuel_cost`,
             `tabActivity Planning`.`name` as `activity` 
             FROM `tabActivity Planning`) as `expense_repo` on `expense_repo`.`activity` = `tabActivity Planning`.`name`
    ) as `activity` ON `activity`.`project` = `tabConstruction Project`.`name`
    )
    WHERE 
    `tabConstruction Project`.`name` = %(project)s
        
        """
                          , {"project":project, "name": None}, as_list=1)

    return data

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

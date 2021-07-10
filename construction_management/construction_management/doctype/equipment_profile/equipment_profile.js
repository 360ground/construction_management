// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Equipment Profile", "model", function (frm) {
    if ((frm.doc.model || "").length > 0) {
        frappe.call({
            method: "frappe.client.get",
            args: {
                doctype: "Model",
                name: frm.doc.model,
            },
            callback: function (data) {
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "equipment_type",
                    data.message.equipment_type
                );

                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "engine",
                    data.message.engine_description
                );

                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "model_name",
                    data.message.model_name
                );

                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "maker",
                    data.message.maker
                );
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "transmission",
                    data.message.transmission
                );

                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "steering",
                    data.message.steering
                );
                frappe.model.set_value(frm.doctype, frm.docname, "cab", data.message.cab);
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "rim_tyres",
                    data.message.tyres
                );

                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "brake",
                    data.message.brake
                );
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "carriage_internal_dimensions",
                    data.message.carriage_internal_dimensions
                );
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "steel_thickness_of_carriage",
                    data.message.steel_thickness_of_carriage
                );
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "hydraulic_lift_of_carriage",
                    data.message.hydraulic_lift_of_carriage
                );
                frappe.model.set_value(
                    frm.doctype,
                    frm.docname,
                    "fuel_tank",
                    data.message.fuel_tank
                );

                console.log("Do it here...");
                frappe.call({
                    method: "frappe.client.get_value",
                    args: {
                        doctype: "Equipment Type",
                        name: data.message.equipment_type,
                        fieldname: ["type", "unit"],
                    },
                    callback: function (data2) {
                        console.log(data2.message.unit)
                        frappe.model.set_value(
                            frm.doctype,
                            frm.docname,
                            "unit",
                            data2.message.unit
                        );
                        refresh_field('unit')
                    },
                });
            },
        });
    }

});


function fetchlast_oddometer(frm) {
    var latestoddo = 0;
    var lastfuel;
    frappe.call({
        method: "frappe.client.get_list",
        args: {
            doctype: "Fuel Log Entry",
            fields: ["odometer_reading_engine_hour", "qty"],
            filters: {
                plate: frm.doc.name,
            },
            parent: "Material Log"
        },
        callback: function (data) {
            console.log("Debug break point")
            for (var i = 0; i < data.message.length; i++) {
                if (
                    latestoddo - 1 <
                    data.message[i].odometer_reading_engine_hour - 1
                ) {
                    latestoddo = data.message[i].odometer_reading_engine_hour;
                    lastfuel = data.message[i].qty;
                }
                if (i + 1 == data.message.length) {
                    if (frm.doc.speedo_meter_reading < latestoddo) {
                        frm.set_value("speedo_meter_reading", latestoddo)
                    }
                }

            }
        }
    });
}


frappe.ui.form.on("Equipment Profile", {
    refresh: function (frm) {
        if (cur_frm.doc.docstatus) {
            //table_fetch_movement(frm);
            table_fetch_maintenanace(frm);
            table_fetch_project_history(frm);
            fetchlast_oddometer(frm);
        }
    },
});

function table_fetch_movement(frm) {
    //get all equipment movement

    frappe.call({
        method: "frappe.client.get_list",
        args: {
            doctype: "Equipment Movement",
            fields: ["driver", "project", "date"],
            filters: {
                plate_number: cur_frm.doc.plate,
            },
            fieldname: [
                "plate",
                "project",
                "status",
                "driver",
                "date",
                "location",
                "remark",
            ],
        },
        callback: function (data) {
            // console.log(data);

            if (data.message) {
                frm.clear_table("driver_history");

                $.each(data.message, function (i, d) {
                    var c = frm.add_child("driver_history");
                    c.driver = data.message[i].driver;
                    c.project = data.message[i].project;
                    c.start_end_date = data.message[i].date;
                    c.cost = 1222; //place holder value will be changed
                    c.note = "note"; //place holder value will be changed
                });
            }

            refresh_field("driver_history");
            frm.layout.refresh_sections();
        },
    });
}

//var driver_project = [];

function table_fetch_maintenanace(frm) {

    //get all maintenanace module
    /**
     frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Equipment Movement",
      fields: "driver, project",
      filters: {
        plate_number: cur_frm.doc.plate,
      },
    },
    callback: function (data) {
      // console.log(data);

      if (data.message) {
        frm.clear_table("driver_history");
        driver_project.push(data.message[0].driver, data.message[0].project);
      }
    },
  });
     */


    frappe.call({
        method: "frappe.client.get_list",
        args: {
            doctype: "Repair Request",
            fields: ["plate_number", "maintenance_type", "cost_total"],
            filters: {
                plate_number: cur_frm.doc.plate,
            },
            fieldname: ["plate_number", "maintenance_type", "cost_total"],
        },
        callback: function (data) {
            // console.log(cur_frm.doc);

            if (data.message) {
                var total_maintenance_cost = 0.0;

                $.each(data.message, function (i, d) {
                    total_maintenance_cost += data.message[i].cost_total;
                    //
                });
                cur_frm.set_value("total_maintenance", total_maintenance_cost);
                refresh_field('total_maintenance');
            }
        },
    });
}


function table_fetch_project_history(frm) {
    //get all equipment movement
    frappe.call({
        method: "frappe.client.get_list",
        args: {
            doctype: "Equipment Log",
            fields: ["name", "project", "report_date"],
            filters: [
                ["plate", "=", cur_frm.doc.plate]
            ],
            fieldname: ["name", "project", "report_date"]
        },
        callback: function (data) {
            console.log(data)
            let parents = []
            const project_map = {}
            data.message.map(v => {
                parents.push(v.name)
                project_map[v.name] = {project: v.project, date: v.report_date}
            })
            frappe.call({
                method: "frappe.client.get_list",
                args: {
                    doctype: "Equipment Status Entry",
                    fields: ["start_time", "end_time", "status", "parent"],
                    filters: [
                        ["parent", "in", parents]
                    ],
                    fieldname: ["start_time", "end_time", "status", "parent"],
                    parent: "Equipment Log"
                },
                callback: function (data) {

                    if (data.message) {
                        frm.clear_table("project_history");
                        $.each(data.message, function (i, d) {
                            var project_entry = project_map[data.message[i].parent]
                            var project = project_entry.project;
                            var report_date = project_entry.date;
                            var c = frm.add_child("project_history");
                            c.project = project; //data.message[i].driver;

                            var time = data.message[i].start_time - data.message[i].end_time;
                            // c.op_hr = data.message[i].start_time - data.message[i].end_time;

                            console.log(
                                "start time and end time",
                                data.message[i].start_time,
                                data.message[i].end_time
                            );
                            var total = data.message[i].end_time - data.message[i].start_time;
                            console.log("Total time ", typeof total);
                            var start = moment(data.message[i].start_time, "HH:mm");
                            console.log(start._i);
                            var end = moment(data.message[i].end_time, "HH:mm");
                            var minutes = end.diff(start, "minutes");
                            // console.log(minutes);
                            var hours = Math.trunc(minutes / 60);
                            var m1 = minutes % 60;
                            var total_t = hours + ":" + m1;
                            console.log(total_t);
                            var total_time = total_t;
                            console.log(cur_frm.doc.standard_fuel_consumption);
                            if (data.message[i].status == "Mobilization") {
                                frappe.call({
                                    method: "frappe.client.get_list",
                                    args: {
                                        doctype: "Material Log",
                                        filters: [
                                            ["date", "=", report_date]
                                        ]
                                    },
                                    callback: function (data) {
                                        if (data.message.length > 0) {
                                            frappe.call({
                                                method: "frappe.client.get_list",
                                                args: {
                                                    doctype: "Fuel Log Entry",
                                                    fields: ["qty"],
                                                    filters: [
                                                        ["parent", "=", data.message[0].name],
                                                        ["plate", "=", cur_frm.doc.name]
                                                    ],
                                                    parent: "Material Log"
                                                },
                                                callback: function (data) {
                                                    console.log(hours)
                                                    if(data.message.length > 0){
                                                        var totalFuel = 0;
                                                        data.message.map(v=> {
                                                                totalFuel += v.qty
                                                            }
                                                        )
                                                        c.fuel_utilization = `${(totalFuel / hours).toFixed(2)} ${(cur_frm.doc.unit + "/Hour")}`

                                                    }else{
                                                        c.fuel_utilization = ("Fuel Log not set.");
                                                    }
                                                    refresh_field("project_history");
                                                }
                                            });
                                        }else{
                                            c.fuel_utilization = ("Fuel Log not set.");
                                            refresh_field("project_history");
                                        }
                                    }
                                });
                                c.op_hr = hours + "Hr (" + minutes + "min)";
                                c.idle_hr = " _ ";
                                c.down_hr = " _ ";

                            } else if ((data.message[i].status == "Payable Idle") || (data.message[i].status == "Non-Payable Idle")) {
                                c.op_hr = " _ ";
                                c.idle_hr = hours + "Hr (" + minutes + "min)";
                                c.down_hr = " _ ";
                                c.fuel_utilization = " _ ";
                            } else {
                                c.op_hr = " _ ";
                                c.idle_hr = " _ ";
                                c.down_hr = hours + "Hr (" + minutes + "min)";
                                c.fuel_utilization = " _ ";
                            }


                        });
                        refresh_field("project_history");
                        frm.layout.refresh_sections();
                    }
                },
            });

        }
    })

}


frappe.ui.form.on("Equipment Profile", {
    refresh: function (frm) {
        frm.add_custom_button(
            __("Operational"),
            function () {
                document_status = "Operational";
                cur_frm.set_df_property("field_name", "read_only", 1);
                cur_frm.set_value("document_status", document_status);
                console.log(cur_frm.doc.document_status);
            },
            __("Status")
        );

        frm.add_custom_button(
            __("Non Operational"),
            function () {
                document_status = "Non Operational";
                cur_frm.set_df_property("field_name", "read_only", 1);
                cur_frm.set_value("document_status", document_status);
                console.log(cur_frm.doc.document_status);
            },
            __("Status")
        );
    },
});

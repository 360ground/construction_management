// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt


function setFilter(frm) {
  console.log("trying")
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Human Resource Request",
      fieldname: ["name"],
      filters: {
        project: frm.doc.project || "",
      },
    },
    callback: function (data) {
      if (data) {
        var parents = data.message.map(v => v.name)
        frm.set_query("role", "manpower", function (doc) {
          return {
            filters: {
              parent: ["in", [...parents,"placeholderaq"]]
            }
          }
        });
      }
    },
  });
  
}


frappe.ui.form.on('HR Log', {
  refresh: function (frm) {
    
  },
  project: function (frm) {
    setFilter(frm)
  },
  manpower: function (frm) {
    setFilter(frm)
  }
});

// frappe.ui.form.on("HR Log Entry", "manpower", function(frm) {
//     frm.set_query("role", function() {
//     	var project = frm.doc.project;
//     	console.log("project : "+project);
//         return {
//             "filters": {
//                 "parent": project
//             }
//         };
//     });
// });

frappe.ui.form.on('HR Log', 'onload', function (frm) {
  setFilter(frm)
  frm.set_query("role", "manpower", function (doc) {
    return {
      filters: {
        parent: ["in", ["placeholderaq"]]
      }
    }
  });
    frm.set_value("date", frappe.datetime.add_days(frappe.datetime.nowdate(), 0));
})


/**

frappe.ui.form.on("HR Log Entry", {
  role: function(frm) {
  var project = frm.doc.project;

    if(typeof project !== 'undefined') {
      frm.set_query("role", function() {
    	var project = frm.doc.project;
    	console.log("project : "+project);
        return {
            "filters": {
                "parent": project
            }
        };
    	});
    }
  }
});




 */




$(document).ready(function () {


      $.ajax({
      type: "POST",
      url: "/listado_todosestablecimientos",
      data:  JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {

        $("#loading").hide();
        arregloEstablecimientos=data.establecimiento;
        let mensaje = "Establecimientos:\n\n";
        arregloEstablecimientos.forEach(item => {
            mensaje += `ID: ${item.id_establecimiento}\n`;
            mensaje += `Nombre: ${item.nombre}\n`;
            mensaje += `Direccion: ${item.direccion}\n`;
            mensaje += `Comuna: ${item.comuna}\n`;
            mensaje += `Email: ${item.email}\n\n`;
            mensaje += `Num. Cel.: ${item.numcelular}\n\n`;
            mensaje += `Representante: ${item.representante}\n\n`;
             });

        
        
        const tbody = $("#tablaEstablecimiento tbody");
        tbody.empty(); 
            
        arregloEstablecimientos.forEach(item => {
            const fila = `
                <tr>
                    <td>${item.id_establecimiento}</td>
                    <td>${item.nombre}</td>
                    <td>${item.direccion}</td>
                    <td>${item.comuna}</td>
                    <td>${item.email}</td>
                    <td>${item.numcelular}</td>
                    <td>${item.representante}</td>
                </tr>
            `;
            tbody.append(fila);
        });
        
      },
       error: function (jqXHR) {
        if (jqXHR.status === 401) {
          alert("Credenciales inválidas");
        } else {
          alert("Error de red o servidor");
        }
        $("#loading").hide();
        $("#tablaEstablecimiento").hide();
      }
    
    });
  });


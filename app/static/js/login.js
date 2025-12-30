
$(document).ready(function () {
  
  $("#loginForm").on("submit", function (e) {
    e.preventDefault();
    var formData = new FormData(document.getElementById("loginForm"));

    const usuario = formData.get('usuario');
    const password = formData.get('password');

    const jsonData = JSON.stringify({ usuario, password });

    $.ajax({
      type: "POST",
      url: "/login",
      data: jsonData,
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").removeClass("d-none");
        $("#loginBtn").prop("disabled", true); 
      },
      success: function (data) {
        $("#loading").addClass("d-none");
        $("#loginBtn").prop("disabled", false);
        if (data.status === "ok") {
          $("#SessionuserNT").val(formData.get('usuario'));
          $("#token").val(data.token);
          $("#form-login-val").submit();
          localStorage.setItem("token", data.token);
          window.location.href = "/base";
        } else {
          alert("Error: " + data.mensaje);
        }
      },
      error: function (jqXHR) {
        $("#loading").addClass("d-none");
        $("#loginBtn").prop("disabled", false);

        if (jqXHR.status === 401) {
          alert("Credenciales inválidas");
        } else {
          alert("Error de red o servidor");
        }
      }
    });
  });
});
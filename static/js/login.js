$(document).ready(function () {
  $("#loginForm").on("submit", function (e) {
    e.preventDefault();
    var formData = new FormData(document.getElementById("loginForm"));
    var usuario = formData.get('usuario');
    var password = formData.get('password');

    $.ajax({
      type: "POST",
      url: "/login",
      data: JSON.stringify({ usuario, password }),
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
          localStorage.setItem("token", data.token); // Guardamos token para AJAX
          window.location.href = "/base";
        } else {
          alert("Error: " + data.mensaje);
        }
      },
      error: function (jqXHR) {
        $("#loading").addClass("d-none");
        $("#loginBtn").prop("disabled", false);
        if (jqXHR.status === 401) alert("Credenciales inválidas");
        else alert("Error de red o servidor");
      }
    });
  });
});

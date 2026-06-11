class UserModel {
  final int id;
  final String nombre;
  final String apellidos;
  final String email;
  final String rol;
  final bool activo;

  UserModel({
    required this.id,
    required this.nombre,
    required this.apellidos,
    required this.email,
    required this.rol,
    required this.activo,
  });

  String get nombreCompleto => '$nombre $apellidos';

  bool get isAdmin => rol == 'admin';
  bool get isParroco => rol == 'parroco';
  bool get isSecretaria => rol == 'secretaria';
  bool get isCatequista => rol == 'catequista';

  bool hasRole(List<String> roles) => roles.contains(rol);

  factory UserModel.fromJson(Map<String, dynamic> json) => UserModel(
        id: json['id'],
        nombre: json['nombre'],
        apellidos: json['apellidos'],
        email: json['email'],
        rol: json['rol'],
        activo: json['activo'],
      );

  Map<String, dynamic> toJson() => {
        'id': id,
        'nombre': nombre,
        'apellidos': apellidos,
        'email': email,
        'rol': rol,
        'activo': activo,
      };
}

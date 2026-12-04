
import { useState } from "react";
import styles from "../styles/CrearFinca.module.css";

function CrearFinca() {

    const [nombre, setNombre] = useState("");
    const [geometria, setGeometria] = useState("");
    const [crs, setCrs] = useState("EPSG:23030");

    const [mensaje, setMensaje] = useState("");
    const [error, setError] = useState("");

    const crearFinca = async (e) => {
        e.preventDefault();

        setMensaje("");
        setError("");

        try {
            const respuesta = await fetch("http://127.0.0.1:8000/fincas", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    nombre,
                    geometria,
                    crs
                })
            });

            const datos = await respuesta.json();

            if (!respuesta.ok) {
                throw new Error(datos.detail || "Error al crear la finca");
            }

            setMensaje("Finca creada correctamente");

            setNombre("");
            setGeometria("");
            setCrs("EPSG:23030");

        } catch (error) {
            setError(error.message);
        }
    };

    return (
        <section className={styles.formularioSeccion}>

            <form
                className={styles.formulario}
                onSubmit={crearFinca}
            >

                <div className={styles.campo}>
                    <label htmlFor="nombre">
                        Nombre de la finca
                    </label>

                    <input
                        id="nombre"
                        type="text"
                        placeholder="Ej. Finca Los Pinarejos"
                        value={nombre}
                        onChange={(e) => setNombre(e.target.value)}
                        required
                    />
                </div>

                <div className={styles.campo}>
                    <label htmlFor="geometria">
                        Geometría (WKT)
                    </label>

                    <textarea
                        id="geometria"
                        placeholder="POLYGON ((...))"
                        value={geometria}
                        onChange={(e) => setGeometria(e.target.value)}
                        required
                    />

                    <span className={styles.ayuda}>
                        Introduce la geometría del polígono en formato WKT.
                    </span>
                </div>

                <div className={styles.campo}>
                    <label htmlFor="crs">
                        Sistema de coordenadas (CRS)
                    </label>

                    <input
                        id="crs"
                        type="text"
                        value={crs}
                        onChange={(e) => setCrs(e.target.value)}
                        placeholder="EPSG:23030"
                        required
                    />
                </div>

                <button
                    type="submit"
                    className={styles.botonCrear}
                >
                    Crear finca
                </button>

            </form>

            {mensaje && (
                <p className={styles.mensajeExito}>
                    {mensaje}
                </p>
            )}

            {error && (
                <p className={styles.mensajeError}>
                    {error}
                </p>
            )}

        </section>
    );
}

export default CrearFinca;

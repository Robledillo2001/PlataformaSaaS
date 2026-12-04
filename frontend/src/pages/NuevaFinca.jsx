import CrearFinca from '../components/CrearFinca'
import styles from "../styles/CrearFinca.module.css";

function NuevaFinca() {
    return (
        <section>
            <div className={styles.formularioCabecera}>
                <h2>Crear nueva finca</h2>
                <p>Introduce los datos para registrar una finca.</p>
            </div>
            <CrearFinca />
        </section>
    )
}

export default NuevaFinca
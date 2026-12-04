import MapaFinca from "../components/MapaFinca";
import { useParams } from 'react-router-dom'

function DetalleFinca() {
    const { id } = useParams()
    return (
        <section>
            <MapaFinca id={id}/>
        </section>
     );
}

export default DetalleFinca;
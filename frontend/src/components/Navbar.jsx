import { NavLink } from 'react-router-dom'
import styles from '../styles/Navbar.module.css'
function Navbar() {
    return ( 
        <header className={styles.navbar}>
            <h1>Plataforma DENDRON</h1>

            <nav>
                <NavLink to="/">Inicio</NavLink>
                <NavLink to="/fincas">Fincas</NavLink>
                <NavLink to="/fincas/nueva">Nueva finca</NavLink>
            </nav>
        </header>
     );
}

export default Navbar;
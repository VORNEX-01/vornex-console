import { Link } from 'react-router-dom'
import {
  Activity, ArrowRight, Boxes, ChartNoAxesCombined,
  Package, ShieldCheck, Users, Workflow,
} from 'lucide-react'

const SOURCE_URL = 'https://github.com/Miftah-Fentaw/React-admin-template'

const MODULES = [
  { icon: Users, title: 'Customers & team', description: 'Organize users, roles, profiles and account activity.' },
  { icon: Package, title: 'Products & orders', description: 'Manage your catalog, stock levels, payments and fulfillment.' },
  { icon: Workflow, title: 'Projects & delivery', description: 'Track progress, ownership, milestones and invoices.' },
  { icon: ChartNoAxesCombined, title: 'Analytics', description: 'Understand revenue, traffic and performance trends.' },
]
const PRINCIPLES = [
  { icon: Activity, title: 'One clear overview', description: 'Key business signals and recent changes, without dashboard clutter.' },
  { icon: Boxes, title: 'Modular by design', description: 'Separate feature services make the workspace easier to extend.' },
  { icon: ShieldCheck, title: 'Built to evolve', description: 'Typed forms, validation, reusable UI and a replaceable API layer.' },
]
const PALETTE = [
  { name: 'Ink', hex: '#0B1017', color: '#0B1017' },
  { name: 'Signal', hex: '#FF654F', color: '#FF654F' },
  { name: 'Mineral', hex: '#82C5AD', color: '#82C5AD' },
  { name: 'Glacier', hex: '#8EB8D4', color: '#8EB8D4' },
  { name: 'Saffron', hex: '#E3B66C', color: '#E3B66C' },
]

export function LandingPage() {
  return (
    <div className="console-landing">
      <header className="console-landing__header">
        <Link to="/" className="console-landing__brand" aria-label="Vornex Console home">
          <span className="console-landing__mark">V</span>
          <span>Vornex <b>Console</b></span>
        </Link>
        <nav className="console-landing__nav" aria-label="Main navigation">
          <a href="#modules">Modules</a>
          <a href="#principles">Why Console</a>
          <a href="#palette">Color system</a>
          <a href="#foundation">Foundation</a>
        </nav>
        <Link to="/dashboard" className="btn btn--primary btn--sm">
          Open workspace <ArrowRight size={15} aria-hidden="true" />
        </Link>
      </header>

      <main>
        <section className="console-landing__hero">
          <div className="console-landing__orb console-landing__orb--one" />
          <div className="console-landing__orb console-landing__orb--two" />
          <div className="console-landing__hero-inner">
            <p className="console-landing__eyebrow"><span /> BUSINESS OPERATIONS WORKSPACE</p>
            <h1>Run the details.<br /><em>See the whole picture.</em></h1>
            <p className="console-landing__lede">
              A focused control center for customers, products, orders, projects and revenue.
              Everything important, connected in one clean workspace.
            </p>
            <div className="console-landing__actions">
              <Link to="/dashboard" className="btn btn--primary btn--lg">
                Enter workspace <ArrowRight size={17} aria-hidden="true" />
              </Link>
              <a href="#modules" className="console-landing__secondary">Explore the modules</a>
            </div>
            <div className="console-landing__proof">
              <span><i /> Responsive interface</span>
              <span><i /> Light & dark themes</span>
              <span><i /> Secure API architecture</span>
            </div>
          </div>
          <div className="console-landing__visual" aria-hidden="true">
            <div className="console-landing__visual-top">
              <span className="console-landing__visual-mark">V</span>
              <span>OPERATIONS OVERVIEW</span>
              <span className="console-landing__visual-live"><i /> PREVIEW</span>
            </div>
            <div className="console-landing__visual-metrics">
              <div><small>REVENUE Â· SAMPLE</small><strong>$82,450</strong><span>+8.4%</span></div>
              <div><small>ORDERS Â· SAMPLE</small><strong>128</strong><span>+6.2%</span></div>
              <div><small>CUSTOMERS Â· SAMPLE</small><strong>44</strong><span>+4.7%</span></div>
            </div>
            <div className="console-landing__visual-chart">
              <div className="console-landing__chart-head"><b>Revenue overview</b><small>ILLUSTRATIVE DATA</small></div>
              <div className="console-landing__chart-bars">
                {[42,34,49,45,62,54,72,66,83,77,94,88].map((height,index) => (
                  <i key={index} style={{height:height+'%'}} />
                ))}
              </div>
            </div>
            <div className="console-landing__visual-foot">
              <span><i /> Workspace activity</span><span>One connected view</span>
            </div>
          </div>
        </section>

        <section className="console-landing__section" id="modules">
          <div className="console-landing__section-head">
            <p className="console-landing__eyebrow">THE WORKSPACE</p>
            <h2>Every core workflow has a place.</h2>
            <p>Move between the records and decisions that keep your business moving.</p>
          </div>
          <div className="console-landing__module-grid">
            {MODULES.map(({icon:Icon,title,description},index) => (
              <article className="console-landing__module" key={title}>
                <span className="console-landing__module-icon"><Icon size={19} aria-hidden="true" /></span>
                <small>0{index+1}</small>
                <h3>{title}</h3>
                <p>{description}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="console-landing__principles" id="principles">
          <div className="console-landing__section-head">
            <p className="console-landing__eyebrow">DESIGNED FOR CLARITY</p>
            <h2>Less friction between data and decisions.</h2>
          </div>
          <div className="console-landing__principle-list">
            {PRINCIPLES.map(({icon:Icon,title,description}) => (
              <article key={title}>
                <Icon size={21} aria-hidden="true" />
                <div><h3>{title}</h3><p>{description}</p></div>
              </article>
            ))}
          </div>
        </section>

        <section className="console-landing__palette" id="palette">
          <div className="console-landing__palette-copy">
            <p className="console-landing__eyebrow">A QUIETER KIND OF COLOR</p>
            <h2>Designed around a<br /><em>balanced spectrum.</em></h2>
            <p>Ink creates focus. Signal red marks the important actions, mineral green carries status, while glacier blue and saffron add contrast in measured doses.</p>
          </div>
          <div className="console-landing__swatches">
            {PALETTE.map((swatch,index) => (
              <div className="console-landing__swatch" key={swatch.name}>
                <span className="console-landing__swatch-color" style={{background:swatch.color}} />
                <div><strong>{swatch.name}</strong><small>{swatch.hex}</small></div>
                <span className="console-landing__swatch-index">0{index+1}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="console-landing__foundation" id="foundation">
          <div>
            <p className="console-landing__eyebrow">ENGINEERED TO EXTEND</p>
            <h2>A solid foundation.<br /><em>Room to make it yours.</em></h2>
            <p>
              React 19, TypeScript and Vite on the frontend. Django REST Framework,
              JWT authentication and PostgreSQL on the backend. A clean API boundary
              keeps each module focused and maintainable.
            </p>
          </div>
          <div className="console-landing__stack">
            {['React 19','TypeScript','Vite','TanStack Query','Django REST','PostgreSQL','JWT','Zod'].map((item) => <span key={item}>{item}</span>)}
          </div>
        </section>
      </main>

      <footer className="console-landing__footer">
        <Link to="/" className="console-landing__brand"><span className="console-landing__mark">V</span><span>Vornex <b>Console</b></span></Link>
        <p>Business operations, brought into focus. Â· Made by Vornex</p>
        <a href={SOURCE_URL} target="_blank" rel="noopener noreferrer">Original project & license <ArrowRight size={13} /></a>
      </footer>
    </div>
  )
}


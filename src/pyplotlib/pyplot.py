"""Small pyplot-like interface built on top of pyplotlib.Plotter."""

from .plotter import Plotter

_current_plot = None
_draw_options = {}
_dirty = False
_global_style = {
    "experiment": "CMS",
    "lumi": 0,
    "year": 0,
    "energy": "13 TeV",
    "extraText": "Internal",
    "pubStyle": False,
}


def _apply_style(plot):
    plot.setExperiment(_global_style["experiment"])
    plot.setLumi(_global_style["lumi"])
    plot.setYear(_global_style["year"])
    plot.setEnergy(_global_style["energy"])
    plot.setExtraText(_global_style["extraText"])
    plot.setPubStyle(_global_style["pubStyle"])


def _get_plot():
    if _current_plot is None:
        figure()
    return _current_plot


def _render():
    global _dirty
    plot = _get_plot()
    if not plot.histogram:
        return None
    canvas = plot.Draw(**_draw_options)
    _dirty = False
    return canvas


def style(experiment="CMS", lumi=0, year=0, energy="13 TeV", extraText="Internal", pubStyle=False):
    """Set experiment-wide defaults that persist across new figures."""
    global _dirty
    _global_style.update(
        experiment=experiment,
        lumi=lumi,
        year=year,
        energy=energy,
        extraText=extraText,
        pubStyle=pubStyle,
    )
    if _current_plot is not None:
        _apply_style(_current_plot)
        _dirty = True


def figure(canvName="can", w=800, h=600):
    """Start a fresh plot while keeping the global style."""
    global _current_plot, _draw_options, _dirty
    _current_plot = Plotter()
    _apply_style(_current_plot)
    _current_plot.figure(canvName, w, h)
    _draw_options = {}
    _dirty = False
    return _current_plot


def hist(histo, **kwargs):
    """Add a ROOT TH1. A lone plt.hist(h) is rendered immediately."""
    global _dirty
    first_plot = _current_plot is None
    plot = _get_plot()
    result = plot.hist(histo, **kwargs)
    _dirty = True
    # Preserve the one-line quick-look API without redrawing after every
    # histogram in a normal multi-hist analysis figure.
    if first_plot:
        _render()
    return result


def xaxis(label="X-axis", xrange=()):
    global _dirty
    _get_plot().set_xaxis(label, xrange)
    _dirty = True


def yaxis(label="Events", yrange=(0.01, 1E8)):
    global _dirty
    _get_plot().set_yaxis(label, yrange)
    _dirty = True


def ratio_axis(label="obs/exp", yrange=(0, 2)):
    global _dirty
    _get_plot().set_yaxis_ratio(label, yrange)
    _dirty = True


def legend(pos=None, fontsize=0.03, col=1):
    global _dirty
    _get_plot().legend(pos=pos, fontsize=fontsize, col=col)
    _dirty = True


def caption(text):
    global _dirty
    _get_plot().set_extraTextCaption(text)
    _dirty = True


def draw(**kwargs):
    """Render with Plotter.Draw options; supplied options persist for this figure."""
    global _draw_options, _dirty
    _draw_options.update(kwargs)
    _dirty = True
    return _render()


def show(**kwargs):
    """Render/update the current canvas."""
    if kwargs:
        return draw(**kwargs)
    if _dirty:
        return _render()
    plot = _get_plot()
    if plot.canvas is not None:
        plot.canvas.Draw()
    return plot.canvas


def savefig(filename, **kwargs):
    """Render pending changes and save the current canvas."""
    if kwargs:
        draw(**kwargs)
    elif _dirty:
        _render()
    plot = _get_plot()
    plot.savefig(filename)


def current():
    """Return the current Plotter for uncommon/advanced settings."""
    return _get_plot()

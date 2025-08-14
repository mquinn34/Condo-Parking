import os
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import (LoginManager, login_user, current_user, logout_user, login_required)

from datetime import date
from flask_migrate import Migrate
from models import db, User, Reservation
from forms import RegisterForm, LoginForm, ProfileForm, PasswordForm , ReserveForm
from sqlalchemy import and_ , asc, desc

load_dotenv()

def create_app():
    app = Flask(__name__)
    # Config
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///parking.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Extensions
    db.init_app(app)
    Migrate(app, db)

    login_manager = LoginManager(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id)) 

    
    with app.app_context():
        db.create_all()

    # ---------- Routes ----------
    @app.route("/")
    @login_required
    def home():
        reservations = (Reservation.query.order_by(asc(Reservation.start_date), asc(Reservation.unit)).all())
        return render_template("index.html", reservations=reservations)

    # Register Page

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("home"))

        form = RegisterForm()
        if form.validate_on_submit():
            existing = User.query.filter_by(email=form.email.data.lower()).first()
            if existing:
                flash("Email already registered.", "danger")
                return redirect(url_for("register"))

            user = User(
                name=form.name.data.strip(),
                unit=form.unit.data.strip(),
                email=form.email.data.lower()
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()

            login_user(user)
            flash("Account created!", "success")
            return redirect(url_for("home"))

        return render_template("register.html", form=form)


    # Login Page

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("home"))

        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower()).first()
            if not user or not user.check_password(form.password.data):
                flash("Invalid email or password.", "danger")
                return redirect(url_for("login"))

            # Remember me support (make sure LoginForm has 'remember')
            login_user(user, remember=getattr(form, "remember", None) and form.remember.data)

            flash("Logged in.", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("home"))

        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Logged out.", "info")
        return redirect(url_for("login"))
    

    # Profile Page

    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def profile():
        pform = ProfileForm(obj=current_user)  # prefill with current values
        pwform = PasswordForm()

        # Update name/unit
        if pform.submit.data and pform.validate_on_submit():
            changed = False
            name = pform.name.data.strip()
            unit = pform.unit.data.strip()
            if current_user.name != name:
                current_user.name = name; changed = True
            if current_user.unit != unit:
                current_user.unit = unit; changed = True
            if changed:
                db.session.commit()
                flash("Profile updated.", "success")
            else:
                flash("No changes to save.", "info")
            return redirect(url_for("profile"))

        # Update password
        if pwform.submit_pw.data and pwform.validate_on_submit():
            if pwform.new_password.data:
                current_user.set_password(pwform.new_password.data)
                db.session.commit()
                flash("Password updated.", "success")
            else:
                flash("Enter a new password to update.", "warning")
            return redirect(url_for("profile"))
        
        my_reservations = (Reservation.query.filter_by(name=current_user.name, unit=current_user.unit).order_by(desc(Reservation.start_date)).all())

        return render_template("profile.html", pform=pform, pwform=pwform, my_reservations=my_reservations)


    # Reserve A Spot

    @app.route("/reserve", methods=["GET", "POST"])
    @login_required
    def reserve():
        form = ReserveForm()
        if form.validate_on_submit():
            start = form.start_date.data
            end   = form.end_date.data

            # basic validations
            if start > end:
                flash("Start date must be before end date.", "warning")
                return render_template("reserve.html", form=form)
            if end < date.today():
                flash("Cannot reserve entirely in the past.", "warning")
                return render_template("reserve.html", form=form)

            # OPTIONAL: prevent double-booking (one spot total)
            overlap = Reservation.query.filter(
                and_(Reservation.start_date <= end,
                    Reservation.end_date >= start)
            ).first()
            if overlap:
                flash("Those dates overlap an existing reservation.", "danger")
                return render_template("reserve.html", form=form)

            res = Reservation(
                name=current_user.name,
                unit=current_user.unit,
                start_date=start,
                end_date=end,
                car_make=form.car_make.data.strip(),
                car_model=form.car_model.data.strip(),
                car_color=form.car_color.data.strip(),
                car_plate=form.car_plate.data.strip()
            )
            db.session.add(res)
            db.session.commit()
            flash("Reservation created!", "success")
            return redirect(url_for("home"))

        return render_template("reserve.html", form=form)


    @app.route("/reservations/<int:res_id>/delete", methods=["POST"])
    @login_required
    def delete_reservation(res_id):
        res = Reservation.query.get_or_404(res_id)

        # Ownership check by snapshot fields
        if res.name != current_user.name or res.unit != current_user.unit:
            flash("You can only delete your own reservation.", "danger")
            return redirect(url_for("home"))

        db.session.delete(res)
        db.session.commit()
        flash("Reservation deleted.", "info")
        return redirect(url_for("home"))



    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)

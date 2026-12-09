--
-- PostgreSQL database dump
--

\restrict SPiGksVIV7uUS3zJKGayZRhoV41arFoFxpETysPVJjFedpdFLhEKo4jHfCXG2de

-- Dumped from database version 16.11
-- Dumped by pg_dump version 16.11

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: agency; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agency (
    id integer NOT NULL,
    name character varying(150) NOT NULL,
    email character varying(255) NOT NULL,
    phone character varying(20),
    website character varying(255),
    country character varying(100) DEFAULT 'Kenya'::character varying,
    city character varying(100),
    address text,
    agency_type character varying(50),
    founded_year integer,
    total_models integer DEFAULT 0,
    commission_pct numeric(5,2) DEFAULT 15.00,
    logo_url text,
    instagram_url text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    password character varying(255) NOT NULL,
    subscription character varying(20) DEFAULT 'free'::character varying NOT NULL,
    CONSTRAINT agency_subscription_check CHECK (((subscription)::text = ANY ((ARRAY['basic'::character varying, 'free'::character varying, 'pro'::character varying])::text[])))
);


--
-- Name: agency_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.agency_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: agency_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.agency_id_seq OWNED BY public.agency.id;


--
-- Name: collaboration_models; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.collaboration_models (
    collaboration_id integer NOT NULL,
    model_id integer NOT NULL,
    role character varying(100),
    fee numeric(10,2)
);


--
-- Name: collaborations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.collaborations (
    id integer NOT NULL,
    title character varying(150) NOT NULL,
    description text,
    job_id integer,
    agency_id integer,
    collab_type character varying(50),
    status character varying(30) DEFAULT 'pending'::character varying,
    partner_name character varying(150),
    partner_email character varying(255),
    partner_phone character varying(20),
    partner_website character varying(255),
    start_date date,
    end_date date,
    deal_value numeric(12,2),
    commission_pct numeric(5,2),
    commission_amount numeric(12,2) GENERATED ALWAYS AS (((deal_value * commission_pct) / (100)::numeric)) STORED,
    currency character varying(10) DEFAULT 'KES'::character varying,
    is_paid boolean DEFAULT false,
    contract_url text,
    signed_at timestamp with time zone,
    is_signed boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: collaborations_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.collaborations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: collaborations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.collaborations_id_seq OWNED BY public.collaborations.id;


--
-- Name: jobs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.jobs (
    id integer NOT NULL,
    title character varying(150) NOT NULL,
    description text,
    agency_id integer,
    assigned_model_id integer,
    job_type character varying(50),
    status character varying(30) DEFAULT 'open'::character varying,
    location character varying(150),
    city character varying(100),
    country character varying(100) DEFAULT 'Kenya'::character varying,
    start_date date,
    end_date date,
    start_time time without time zone,
    end_time time without time zone,
    rate_per_hour numeric(10,2),
    total_hours numeric(6,2),
    total_pay numeric(12,2) GENERATED ALWAYS AS ((rate_per_hour * total_hours)) STORED,
    currency character varying(10) DEFAULT 'KES'::character varying,
    is_paid boolean DEFAULT false,
    gender_required character varying(20),
    min_height_cm numeric(5,1),
    max_height_cm numeric(5,1),
    category_required character varying(50),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: jobs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.jobs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: jobs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.jobs_id_seq OWNED BY public.jobs.id;


--
-- Name: models; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.models (
    id integer NOT NULL,
    first_name character varying(100) NOT NULL,
    last_name character varying(100) NOT NULL,
    email character varying(255) NOT NULL,
    phone character varying(20),
    date_of_birth date,
    gender character varying(20),
    height_cm numeric(5,1),
    weight_kg numeric(5,1),
    bust_cm numeric(5,1),
    waist_cm numeric(5,1),
    hips_cm numeric(5,1),
    shoe_size numeric(4,1),
    eye_color character varying(50),
    hair_color character varying(50),
    category character varying(50),
    experience_yrs integer DEFAULT 0,
    is_available boolean DEFAULT true,
    rate_per_hour numeric(10,2),
    profile_photo_url text,
    portfolio_url text,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    password character varying(255) NOT NULL,
    subscription character varying(20) DEFAULT 'free'::character varying NOT NULL,
    CONSTRAINT models_subscription_check CHECK (((subscription)::text = ANY ((ARRAY['basic'::character varying, 'free'::character varying, 'pro'::character varying])::text[])))
);


--
-- Name: models_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.models_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: models_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.models_id_seq OWNED BY public.models.id;


--
-- Name: agency id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agency ALTER COLUMN id SET DEFAULT nextval('public.agency_id_seq'::regclass);


--
-- Name: collaborations id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaborations ALTER COLUMN id SET DEFAULT nextval('public.collaborations_id_seq'::regclass);


--
-- Name: jobs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs ALTER COLUMN id SET DEFAULT nextval('public.jobs_id_seq'::regclass);


--
-- Name: models id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.models ALTER COLUMN id SET DEFAULT nextval('public.models_id_seq'::regclass);


--
-- Name: agency agency_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agency
    ADD CONSTRAINT agency_email_key UNIQUE (email);


--
-- Name: agency agency_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agency
    ADD CONSTRAINT agency_pkey PRIMARY KEY (id);


--
-- Name: collaboration_models collaboration_models_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaboration_models
    ADD CONSTRAINT collaboration_models_pkey PRIMARY KEY (collaboration_id, model_id);


--
-- Name: collaborations collaborations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaborations
    ADD CONSTRAINT collaborations_pkey PRIMARY KEY (id);


--
-- Name: jobs jobs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_pkey PRIMARY KEY (id);


--
-- Name: models models_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.models
    ADD CONSTRAINT models_email_key UNIQUE (email);


--
-- Name: models models_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.models
    ADD CONSTRAINT models_pkey PRIMARY KEY (id);


--
-- Name: collaboration_models collaboration_models_collaboration_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaboration_models
    ADD CONSTRAINT collaboration_models_collaboration_id_fkey FOREIGN KEY (collaboration_id) REFERENCES public.collaborations(id) ON DELETE CASCADE;


--
-- Name: collaboration_models collaboration_models_model_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaboration_models
    ADD CONSTRAINT collaboration_models_model_id_fkey FOREIGN KEY (model_id) REFERENCES public.models(id) ON DELETE CASCADE;


--
-- Name: collaborations collaborations_agency_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaborations
    ADD CONSTRAINT collaborations_agency_id_fkey FOREIGN KEY (agency_id) REFERENCES public.agency(id) ON DELETE SET NULL;


--
-- Name: collaborations collaborations_job_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collaborations
    ADD CONSTRAINT collaborations_job_id_fkey FOREIGN KEY (job_id) REFERENCES public.jobs(id) ON DELETE SET NULL;


--
-- Name: jobs jobs_agency_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_agency_id_fkey FOREIGN KEY (agency_id) REFERENCES public.agency(id) ON DELETE SET NULL;


--
-- Name: jobs jobs_assigned_model_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_assigned_model_id_fkey FOREIGN KEY (assigned_model_id) REFERENCES public.models(id) ON DELETE SET NULL;


--
-- PostgreSQL database dump complete
--

\unrestrict SPiGksVIV7uUS3zJKGayZRhoV41arFoFxpETysPVJjFedpdFLhEKo4jHfCXG2de

